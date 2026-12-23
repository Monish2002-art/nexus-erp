import csv
import json
from pathlib import Path

from config import DB_PATH, EXPORT_DIR
from database.connection import connect


class ReportService:
    def __init__(self, path=DB_PATH):
        self.path = path

    def query(self, sql, parameters=()):
        db = connect(self.path)
        try:
            return [dict(row) for row in db.execute(sql, parameters).fetchall()]
        finally:
            db.close()

    def top_customers(self):
        return self.query("""
            SELECT c.name, COALESCE(SUM(s.total_amount),0) AS total
            FROM customers c LEFT JOIN sales_orders s ON s.customer_id=c.id
            GROUP BY c.id,c.name ORDER BY total DESC LIMIT 5
        """)

    def category_revenue(self):
        return self.query("""
            SELECT cat.name, SUM(si.line_total) AS revenue
            FROM sales_items si JOIN products p ON p.id=si.product_id
            LEFT JOIN categories cat ON cat.id=p.category_id
            GROUP BY cat.id,cat.name ORDER BY revenue DESC
        """)

    def monthly_sales_growth(self):
        return self.query("""
            WITH monthly AS (
              SELECT substr(order_date,1,7) AS month, SUM(total_amount) AS revenue
              FROM sales_orders GROUP BY substr(order_date,1,7)
            )
            SELECT month,revenue,
              CASE WHEN LAG(revenue) OVER (ORDER BY month) IS NULL THEN 0
                   ELSE ROUND((revenue-LAG(revenue) OVER (ORDER BY month))*100/
                        NULLIF(LAG(revenue) OVER (ORDER BY month),0),2) END AS growth_percent
            FROM monthly ORDER BY month
        """)

    def low_stock(self):
        return self.query("""
            SELECT sku,name,quantity,minimum_stock FROM products
            WHERE quantity < minimum_stock ORDER BY quantity ASC
        """)

    def employee_above_department_average(self):
        return self.query("""
            SELECT e.name,e.performance_score,d.name AS department
            FROM employees e JOIN departments d ON d.id=e.department_id
            WHERE e.performance_score > (
              SELECT AVG(e2.performance_score) FROM employees e2
              WHERE e2.department_id=e.department_id
            )
        """)

    def department_payroll(self):
        return self.query("""
            SELECT d.name,SUM(p.net_salary) AS payroll
            FROM payroll p JOIN employees e ON e.id=p.employee_id
            JOIN departments d ON d.id=e.department_id
            GROUP BY d.id,d.name HAVING SUM(p.net_salary)>0 ORDER BY payroll DESC
        """)

    def project_budget_utilization(self):
        return self.query("""
            SELECT p.project_code,p.name,p.budget,
              COALESCE(SUM(e.amount),0) AS expenses,
              ROUND(CASE WHEN p.budget=0 THEN 0 ELSE SUM(COALESCE(e.amount,0))*100/p.budget END,2) AS utilization
            FROM projects p LEFT JOIN expenses e ON e.project_id=p.id
            GROUP BY p.id,p.project_code,p.name,p.budget
        """)

    def supplier_purchase_volume(self):
        return self.query("""
            SELECT s.name,COALESCE(SUM(po.total_amount),0) AS purchase_volume
            FROM suppliers s LEFT JOIN purchase_orders po ON po.supplier_id=s.id
            GROUP BY s.id,s.name ORDER BY purchase_volume DESC
        """)

    def inactive_customers(self, days=90):
        return self.query("""
            SELECT c.customer_code,c.name,MAX(s.order_date) AS last_purchase
            FROM customers c LEFT JOIN sales_orders s ON s.customer_id=c.id
            GROUP BY c.id,c.customer_code,c.name
            HAVING last_purchase IS NULL OR last_purchase < date('now',?)
        """, (f"-{days} days",))

    def consolidated(self):
        return self.query("""
            SELECT d.name AS department,e.name AS employee,p.name AS project,
                   t.title AS task,t.status,t.completion_percent
            FROM departments d LEFT JOIN employees e ON e.department_id=d.id
            LEFT JOIN project_assignments pa ON pa.employee_id=e.id
            LEFT JOIN projects p ON p.id=pa.project_id
            LEFT JOIN tasks t ON t.project_id=p.id AND t.assigned_employee_id=e.id
        """)

    def overdue_payments(self):
        return self.query("""
            SELECT i.invoice_number,c.name,i.due_date,
              i.total_amount-COALESCE((SELECT SUM(amount) FROM payments p WHERE p.invoice_id=i.id),0) AS outstanding
            FROM invoices i JOIN sales_orders s ON s.id=i.sales_order_id
            JOIN customers c ON c.id=s.customer_id
            WHERE i.status!='Paid' AND i.due_date < date('now')
        """)

    def profit_loss(self):
        return self.query("""
            SELECT substr(month,1,7) AS month,
                   SUM(income) AS revenue,SUM(expense) AS expenses,
                   SUM(income-expense) AS profit
            FROM (
              SELECT substr(order_date,1,7) AS month,total_amount AS income,0 AS expense
              FROM sales_orders
              UNION ALL
              SELECT substr(expense_date,1,7) AS month,0 AS income,amount AS expense
              FROM expenses
            ) ledger GROUP BY substr(month,1,7) ORDER BY month
        """)

    def high_sales_low_stock(self):
        return self.query("""
            SELECT p.name,SUM(si.quantity) AS sold,p.quantity AS remaining
            FROM products p JOIN sales_items si ON si.product_id=p.id
            GROUP BY p.id,p.name,p.quantity
            HAVING sold>5 AND p.quantity<10 ORDER BY sold DESC
        """)

    def projects_over_budget(self):
        return self.query("""
            SELECT p.project_code,p.name,p.budget,
                   COALESCE(SUM(e.amount),0) AS expense
            FROM projects p LEFT JOIN expenses e ON e.project_id=p.id
            GROUP BY p.id,p.project_code,p.name,p.budget
            HAVING expense>p.budget
        """)

    def department_expenditure_percentage(self):
        return self.query("""
            WITH dept AS (
              SELECT d.name,COALESCE(SUM(p.net_salary),0) AS expenditure
              FROM departments d LEFT JOIN employees e ON e.department_id=d.id
              LEFT JOIN payroll p ON p.employee_id=e.id GROUP BY d.id,d.name
            )
            SELECT name,expenditure,
              ROUND(expenditure*100/NULLIF((SELECT SUM(expenditure) FROM dept),0),2) AS percentage
            FROM dept ORDER BY expenditure DESC
        """)

    def dashboard(self):
        def scalar(sql):
            db=connect(self.path)
            try:return db.execute(sql).fetchone()[0]
            finally:db.close()
        return {
            "employees":scalar("SELECT COUNT(*) FROM employees"),
            "customers":scalar("SELECT COUNT(*) FROM customers"),
            "products":scalar("SELECT COUNT(*) FROM products"),
            "sales":scalar("SELECT COALESCE(SUM(total_amount),0) FROM sales_orders"),
            "purchases":scalar("SELECT COALESCE(SUM(total_amount),0) FROM purchase_orders"),
            "inventory_value":scalar("SELECT COALESCE(SUM(quantity*unit_cost),0) FROM products"),
            "monthly_revenue":scalar("SELECT COALESCE(SUM(total_amount),0) FROM sales_orders WHERE substr(order_date,1,7)=substr(date('now'),1,7)"),
            "monthly_expenses":scalar("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE substr(expense_date,1,7)=substr(date('now'),1,7)"),
            "outstanding":scalar("SELECT COALESCE(SUM(i.total_amount-Coalesce((SELECT SUM(p.amount) FROM payments p WHERE p.invoice_id=i.id),0)),0) FROM invoices i WHERE i.status!='Paid'")
        }

    def export_csv(self, title, rows):
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path=EXPORT_DIR/f"{title}.csv"
        if not rows:
            path.write_text("",encoding="utf-8")
            return path
        with path.open("w",newline="",encoding="utf-8") as handle:
            writer=csv.DictWriter(handle,fieldnames=rows[0].keys())
            writer.writeheader();writer.writerows(rows)
        return path

    def export_json(self, title, rows):
        EXPORT_DIR.mkdir(parents=True,exist_ok=True)
        path=EXPORT_DIR/f"{title}.json"
        path.write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf-8")
        return path
