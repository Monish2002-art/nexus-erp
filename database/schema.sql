PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS roles (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 username TEXT UNIQUE NOT NULL,
 password_hash TEXT NOT NULL,
 salt TEXT NOT NULL,
 role_id INTEGER NOT NULL,
 employee_id INTEGER,
 active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(role_id) REFERENCES roles(id)
);

CREATE TABLE IF NOT EXISTS permissions (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 role_id INTEGER NOT NULL,
 permission_name TEXT NOT NULL,
 UNIQUE(role_id, permission_name),
 FOREIGN KEY(role_id) REFERENCES roles(id)
);

CREATE TABLE IF NOT EXISTS departments (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT UNIQUE NOT NULL,
 location TEXT
);

CREATE TABLE IF NOT EXISTS employees (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 employee_code TEXT UNIQUE NOT NULL,
 name TEXT NOT NULL,
 department_id INTEGER NOT NULL,
 designation TEXT NOT NULL,
 base_salary REAL NOT NULL CHECK(base_salary >= 0),
 performance_score REAL NOT NULL DEFAULT 0 CHECK(performance_score BETWEEN 0 AND 100),
 status TEXT NOT NULL DEFAULT 'Active',
 FOREIGN KEY(department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS attendance (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 employee_id INTEGER NOT NULL,
 work_date TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('Present','Absent','Late','Leave')),
 check_in TEXT,
 UNIQUE(employee_id, work_date),
 FOREIGN KEY(employee_id) REFERENCES employees(id)
);

CREATE TABLE IF NOT EXISTS leave_requests (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 employee_id INTEGER NOT NULL,
 start_date TEXT NOT NULL,
 end_date TEXT NOT NULL,
 reason TEXT,
 status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Approved','Rejected')),
 approved_by INTEGER,
 FOREIGN KEY(employee_id) REFERENCES employees(id),
 FOREIGN KEY(approved_by) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS payroll (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 employee_id INTEGER NOT NULL,
 pay_month TEXT NOT NULL,
 working_days INTEGER NOT NULL,
 payable_days REAL NOT NULL,
 gross_salary REAL NOT NULL,
 deductions REAL NOT NULL DEFAULT 0,
 net_salary REAL NOT NULL,
 generated_by INTEGER,
 UNIQUE(employee_id, pay_month),
 FOREIGN KEY(employee_id) REFERENCES employees(id),
 FOREIGN KEY(generated_by) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS customers (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 customer_code TEXT UNIQUE NOT NULL,
 name TEXT NOT NULL,
 category TEXT,
 phone TEXT,
 email TEXT,
 address TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS suppliers (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 supplier_code TEXT UNIQUE NOT NULL,
 name TEXT NOT NULL,
 phone TEXT,
 email TEXT,
 outstanding REAL NOT NULL DEFAULT 0 CHECK(outstanding >= 0)
);

CREATE TABLE IF NOT EXISTS categories (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 sku TEXT UNIQUE NOT NULL,
 name TEXT NOT NULL,
 category_id INTEGER,
 supplier_id INTEGER,
 unit_price REAL NOT NULL CHECK(unit_price >= 0),
 unit_cost REAL NOT NULL CHECK(unit_cost >= 0),
 quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
 minimum_stock INTEGER NOT NULL DEFAULT 0 CHECK(minimum_stock >= 0),
 status TEXT NOT NULL DEFAULT 'Active',
 FOREIGN KEY(category_id) REFERENCES categories(id),
 FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS inventory_transactions (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 product_id INTEGER NOT NULL,
 transaction_type TEXT NOT NULL CHECK(transaction_type IN ('IN','OUT','DAMAGE','ADJUST','RETURN')),
 quantity INTEGER NOT NULL CHECK(quantity >= 0),
 reference_type TEXT,
 reference_id INTEGER,
 notes TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS purchase_orders (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 po_number TEXT UNIQUE NOT NULL,
 supplier_id INTEGER NOT NULL,
 order_date TEXT NOT NULL DEFAULT CURRENT_DATE,
 status TEXT NOT NULL DEFAULT 'Ordered',
 total_amount REAL NOT NULL DEFAULT 0,
 FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS purchase_items (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 purchase_order_id INTEGER NOT NULL,
 product_id INTEGER NOT NULL,
 quantity INTEGER NOT NULL CHECK(quantity > 0),
 received_quantity INTEGER NOT NULL DEFAULT 0 CHECK(received_quantity >= 0),
 unit_cost REAL NOT NULL CHECK(unit_cost >= 0),
 FOREIGN KEY(purchase_order_id) REFERENCES purchase_orders(id),
 FOREIGN KEY(product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS sales_orders (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 order_number TEXT UNIQUE NOT NULL,
 customer_id INTEGER NOT NULL,
 order_date TEXT NOT NULL DEFAULT CURRENT_DATE,
 discount_percent REAL NOT NULL DEFAULT 0 CHECK(discount_percent BETWEEN 0 AND 100),
 tax_percent REAL NOT NULL DEFAULT 0 CHECK(tax_percent >= 0),
 status TEXT NOT NULL DEFAULT 'Completed',
 subtotal REAL NOT NULL DEFAULT 0,
 total_amount REAL NOT NULL DEFAULT 0,
 FOREIGN KEY(customer_id) REFERENCES customers(id)
);

CREATE TABLE IF NOT EXISTS sales_items (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 sales_order_id INTEGER NOT NULL,
 product_id INTEGER NOT NULL,
 quantity INTEGER NOT NULL CHECK(quantity > 0),
 unit_price REAL NOT NULL CHECK(unit_price >= 0),
 line_total REAL NOT NULL,
 FOREIGN KEY(sales_order_id) REFERENCES sales_orders(id),
 FOREIGN KEY(product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS invoices (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 invoice_number TEXT UNIQUE NOT NULL,
 sales_order_id INTEGER UNIQUE NOT NULL,
 invoice_date TEXT NOT NULL DEFAULT CURRENT_DATE,
 due_date TEXT,
 total_amount REAL NOT NULL,
 status TEXT NOT NULL DEFAULT 'Unpaid',
 FOREIGN KEY(sales_order_id) REFERENCES sales_orders(id)
);

CREATE TABLE IF NOT EXISTS payments (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 invoice_id INTEGER,
 purchase_order_id INTEGER,
 amount REAL NOT NULL CHECK(amount > 0),
 payment_date TEXT NOT NULL DEFAULT CURRENT_DATE,
 payment_type TEXT NOT NULL,
 method TEXT,
 FOREIGN KEY(invoice_id) REFERENCES invoices(id),
 FOREIGN KEY(purchase_order_id) REFERENCES purchase_orders(id),
 CHECK((invoice_id IS NULL) != (purchase_order_id IS NULL))
);

CREATE TABLE IF NOT EXISTS projects (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 project_code TEXT UNIQUE NOT NULL,
 name TEXT NOT NULL,
 manager_employee_id INTEGER,
 budget REAL NOT NULL CHECK(budget >= 0),
 start_date TEXT,
 end_date TEXT,
 status TEXT NOT NULL DEFAULT 'Active',
 FOREIGN KEY(manager_employee_id) REFERENCES employees(id)
);

CREATE TABLE IF NOT EXISTS project_assignments (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 project_id INTEGER NOT NULL,
 employee_id INTEGER NOT NULL,
 role TEXT,
 UNIQUE(project_id, employee_id),
 FOREIGN KEY(project_id) REFERENCES projects(id),
 FOREIGN KEY(employee_id) REFERENCES employees(id)
);

CREATE TABLE IF NOT EXISTS tasks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 project_id INTEGER NOT NULL,
 title TEXT NOT NULL,
 assigned_employee_id INTEGER,
 priority TEXT NOT NULL DEFAULT 'Medium',
 deadline TEXT,
 status TEXT NOT NULL DEFAULT 'Open',
 completion_percent INTEGER NOT NULL DEFAULT 0 CHECK(completion_percent BETWEEN 0 AND 100),
 FOREIGN KEY(project_id) REFERENCES projects(id),
 FOREIGN KEY(assigned_employee_id) REFERENCES employees(id)
);

CREATE TABLE IF NOT EXISTS expenses (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 expense_category TEXT NOT NULL,
 amount REAL NOT NULL CHECK(amount > 0),
 expense_date TEXT NOT NULL DEFAULT CURRENT_DATE,
 description TEXT,
 project_id INTEGER,
 purchase_order_id INTEGER,
 recorded_by INTEGER,
 FOREIGN KEY(project_id) REFERENCES projects(id),
 FOREIGN KEY(purchase_order_id) REFERENCES purchase_orders(id),
 FOREIGN KEY(recorded_by) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS activity_logs (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER,
 action TEXT NOT NULL,
 result TEXT,
 details TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_employee_department ON employees(department_id);
CREATE INDEX IF NOT EXISTS idx_attendance_employee_date ON attendance(employee_id, work_date);
CREATE INDEX IF NOT EXISTS idx_product_category ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales_orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_invoice_order ON invoices(sales_order_id);

CREATE VIEW IF NOT EXISTS customer_purchase_summary AS
SELECT c.id, c.name,
       COUNT(DISTINCT s.id) AS order_count,
       COALESCE(SUM(s.total_amount),0) AS total_purchased
FROM customers c LEFT JOIN sales_orders s ON s.customer_id=c.id
GROUP BY c.id,c.name;

CREATE VIEW IF NOT EXISTS inventory_valuation AS
SELECT p.id,p.sku,p.name,p.quantity,p.unit_cost,p.quantity*p.unit_cost AS stock_value
FROM products p;
