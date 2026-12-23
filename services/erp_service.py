from datetime import date
from functools import reduce

from config import DB_PATH
from database.connection import connect, transaction
from utils.exceptions import ValidationError, InsufficientStockError
from utils.decorators import audit


class ERPService:
    def __init__(self, path=DB_PATH, current_user=None):
        self.path = path
        self.current_user = current_user

    def log_action(self, action, result, details=None):
        with transaction(self.path) as db:
            db.execute(
                "INSERT INTO activity_logs(user_id,action,result,details) VALUES(?,?,?,?)",
                (self.current_user["id"] if self.current_user else None, action, result, details),
            )

    def list_records(self, table, limit=100, search=None):
        allowed = {
            "departments","employees","customers","suppliers","products","sales_orders",
            "purchase_orders","projects","tasks","attendance","leave_requests","payroll",
            "invoices","payments","activity_logs"
        }
        if table not in allowed:
            raise ValidationError("Unknown table.")
        db = connect(self.path)
        try:
            if search:
                cursor = db.execute(
                    f"SELECT * FROM {table} WHERE CAST(name AS TEXT) LIKE ? LIMIT ?",
                    (f"%{search}%",limit),
                )
            else:
                cursor = db.execute(f"SELECT * FROM {table} LIMIT ?",(limit,))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            db.close()

    def add_customer(self, code, name, category="", phone="", email="", address=""):
        if not code.strip() or not name.strip():
            raise ValidationError("Customer code and name are required.")
        with transaction(self.path) as db:
            db.execute(
                "INSERT INTO customers(customer_code,name,category,phone,email,address) "
                "VALUES(?,?,?,?,?,?)",(code.strip(),name.strip(),category,phone,email,address)
            )

    def add_employee(self, code, name, department_id, designation, salary, performance=0):
        if salary < 0:
            raise ValidationError("Salary cannot be negative.")
        with transaction(self.path) as db:
            db.execute(
                "INSERT INTO employees(employee_code,name,department_id,designation,"
                "base_salary,performance_score) VALUES(?,?,?,?,?,?)",
                (code,name,department_id,designation,salary,performance),
            )

    def add_product(self, sku, name, category_id, supplier_id, price, cost, quantity, minimum):
        if price < 0 or cost < 0 or quantity < 0 or minimum < 0:
            raise ValidationError("Product values cannot be negative.")
        with transaction(self.path) as db:
            db.execute(
                "INSERT INTO products(sku,name,category_id,supplier_id,unit_price,"
                "unit_cost,quantity,minimum_stock) VALUES(?,?,?,?,?,?,?,?)",
                (sku,name,category_id,supplier_id,price,cost,quantity,minimum),
            )

    @audit("complete-sales-workflow")
    def create_sale(self, customer_id, items, discount_percent=0, tax_percent=0):
        if not items:
            raise ValidationError("A sale must contain at least one product.")
        if discount_percent < 0 or discount_percent > 100 or tax_percent < 0:
            raise ValidationError("Invalid discount or tax.")
        with transaction(self.path) as db:
            subtotal = 0.0
            checked = []
            for product_id, quantity in items:
                product = db.execute("SELECT * FROM products WHERE id=?",(product_id,)).fetchone()
                if not product:
                    raise ValidationError("Product does not exist.")
                if quantity <= 0:
                    raise ValidationError("Quantity must be greater than zero.")
                if product["quantity"] < quantity:
                    raise InsufficientStockError(
                        f"Insufficient stock for {product['name']}: {product['quantity']} available"
                    )
                checked.append((product,quantity))
                subtotal += product["unit_price"] * quantity

            discount = subtotal * discount_percent / 100
            taxable = subtotal - discount
            tax = taxable * tax_percent / 100
            total = taxable + tax
            sequence = db.execute("SELECT COUNT(*) AS c FROM sales_orders").fetchone()["c"] + 1
            order_number = f"SO-{date.today().strftime('%Y%m%d')}-{sequence:04d}"
            order_id = db.execute(
                "INSERT INTO sales_orders(order_number,customer_id,discount_percent,"
                "tax_percent,subtotal,total_amount,status) VALUES(?,?,?,?,?,?,?)",
                (order_number,customer_id,discount_percent,tax_percent,subtotal,total,"Completed"),
            ).lastrowid
            for product, quantity in checked:
                line_total = product["unit_price"] * quantity
                db.execute(
                    "INSERT INTO sales_items(sales_order_id,product_id,quantity,"
                    "unit_price,line_total) VALUES(?,?,?,?,?)",
                    (order_id,product["id"],quantity,product["unit_price"],line_total),
                )
                db.execute(
                    "UPDATE products SET quantity=quantity-? WHERE id=?",
                    (quantity,product["id"]),
                )
                db.execute(
                    "INSERT INTO inventory_transactions(product_id,transaction_type,"
                    "quantity,reference_type,reference_id) VALUES(?,?,?,?,?)",
                    (product["id"],"OUT",quantity,"SALES_ORDER",order_id),
                )
            invoice_number = f"INV-{order_number[3:]}"
            invoice_id = db.execute(
                "INSERT INTO invoices(invoice_number,sales_order_id,due_date,total_amount,status)"
                " VALUES(?, ?, date('now','+30 days'), ?, 'Unpaid')",
                (invoice_number,order_id,total),
            ).lastrowid
            return {"order_id":order_id,"invoice_id":invoice_id,"total":round(total,2)}

    @audit("record-payment")
    def record_customer_payment(self, invoice_id, amount, method="Cash"):
        if amount <= 0:
            raise ValidationError("Payment amount must be greater than zero.")
        with transaction(self.path) as db:
            invoice = db.execute("SELECT * FROM invoices WHERE id=?",(invoice_id,)).fetchone()
            if not invoice:
                raise ValidationError("Invoice not found.")
            paid = db.execute(
                "SELECT COALESCE(SUM(amount),0) AS paid FROM payments WHERE invoice_id=?",
                (invoice_id,),
            ).fetchone()["paid"]
            if paid + amount > invoice["total_amount"] + 0.001:
                raise ValidationError("Payment exceeds invoice balance.")
            db.execute(
                "INSERT INTO payments(invoice_id,amount,payment_type,method)"
                " VALUES(?,?, 'Customer',?)",(invoice_id,amount,method)
            )
            if paid + amount >= invoice["total_amount"]:
                db.execute("UPDATE invoices SET status='Paid' WHERE id=?",(invoice_id,))

    @audit("receive-purchase")
    def receive_purchase(self, purchase_order_id, product_id, quantity):
        if quantity <= 0:
            raise ValidationError("Received quantity must be positive.")
        with transaction(self.path) as db:
            item = db.execute(
                "SELECT * FROM purchase_items WHERE purchase_order_id=? AND product_id=?",
                (purchase_order_id,product_id),
            ).fetchone()
            if not item:
                raise ValidationError("Purchase item not found.")
            remaining = item["quantity"] - item["received_quantity"]
            if quantity > remaining:
                raise ValidationError("Received quantity exceeds ordered quantity.")
            db.execute(
                "UPDATE purchase_items SET received_quantity=received_quantity+? "
                "WHERE id=?",(quantity,item["id"])
            )
            db.execute("UPDATE products SET quantity=quantity+? WHERE id=?",(quantity,product_id))
            db.execute(
                "INSERT INTO inventory_transactions(product_id,transaction_type,quantity,"
                "reference_type,reference_id) VALUES(?,?,?,?,?)",
                (product_id,"IN",quantity,"PURCHASE_ORDER",purchase_order_id),
            )
            po = db.execute("SELECT * FROM purchase_orders WHERE id=?",(purchase_order_id,)).fetchone()
            amount = item["unit_cost"] * quantity
            db.execute(
                "INSERT INTO expenses(expense_category,amount,description,purchase_order_id,recorded_by)"
                " VALUES('Procurement',?,?,?,?)",
                (amount,f"Receiving for PO {po['po_number']}",purchase_order_id,
                 self.current_user["id"] if self.current_user else None),
            )
            all_received = db.execute(
                "SELECT COUNT(*) AS c FROM purchase_items "
                "WHERE purchase_order_id=? AND received_quantity < quantity",
                (purchase_order_id,),
            ).fetchone()["c"] == 0
            if all_received:
                db.execute("UPDATE purchase_orders SET status='Received' WHERE id=?",(purchase_order_id,))

    @audit("generate-payroll")
    def generate_payroll(self, employee_id, pay_month):
        with transaction(self.path) as db:
            employee = db.execute("SELECT * FROM employees WHERE id=?",(employee_id,)).fetchone()
            if not employee:
                raise ValidationError("Employee not found.")
            year,month = map(int,pay_month.split("-"))
            import calendar
            working_days = calendar.monthrange(year,month)[1]
            attended = db.execute(
                "SELECT COUNT(*) AS c FROM attendance "
                "WHERE employee_id=? AND substr(work_date,1,7)=?",
                (employee_id,pay_month),
            ).fetchone()["c"]
            present = db.execute(
                "SELECT COUNT(*) AS c FROM attendance "
                "WHERE employee_id=? AND substr(work_date,1,7)=? "
                "AND status IN ('Present','Late')",
                (employee_id,pay_month),
            ).fetchone()["c"]
            payable = present + sum(1 for row in db.execute(
                "SELECT * FROM leave_requests WHERE employee_id=? "
                "AND status='Approved' AND substr(start_date,1,7)<=?"
                " AND substr(end_date,1,7)>=?",
                (employee_id,pay_month,pay_month),
            ))
            payable = min(payable,working_days)
            gross = employee["base_salary"]
            deduction = round(gross * max(0,working_days-payable)/working_days,2)
            net = round(gross-deduction,2)
            db.execute(
                "INSERT INTO payroll(employee_id,pay_month,working_days,payable_days,"
                "gross_salary,deductions,net_salary,generated_by) "
                "VALUES(?,?,?,?,?,?,?,?)",
                (employee_id,pay_month,working_days,payable,gross,deduction,net,
                 self.current_user["id"] if self.current_user else None),
            )
            return {"working_days":working_days,"payable_days":payable,
                    "gross":gross,"deductions":deduction,"net":net}

    def add_project_expense(self, project_id, amount, category="Project", description=""):
        if amount <= 0:
            raise ValidationError("Expense must be positive.")
        with transaction(self.path) as db:
            db.execute(
                "INSERT INTO expenses(expense_category,amount,description,project_id,recorded_by)"
                " VALUES(?,?,?,?,?)",
                (category,amount,description,project_id,
                 self.current_user["id"] if self.current_user else None),
            )
