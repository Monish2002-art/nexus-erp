import shutil
from datetime import date
from pathlib import Path

from config import DB_PATH, SCHEMA_PATH, ROLES, BACKUP_DIR
from database.connection import transaction
from utils.security import hash_password


def initialize(path=DB_PATH):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with transaction(path) as db:
        db.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        db.executemany("INSERT OR IGNORE INTO roles(name) VALUES (?)", [(r,) for r in ROLES])
        existing = db.execute("SELECT id FROM users LIMIT 1").fetchone()
        if existing:
            return None
        password = "admin123"
        digest, salt = hash_password(password)
        db.execute(
            "INSERT INTO users(username,password_hash,salt,role_id) "
            "SELECT 'admin',?,?,id FROM roles WHERE name='Admin'",
            (digest, salt),
        )
        return password


def seed_demo_data(path=DB_PATH):
    with transaction(path) as db:
        if db.execute("SELECT COUNT(*) FROM customers").fetchone()[0]:
            return False
        admin_id = db.execute("SELECT id FROM users LIMIT 1").fetchone()["id"]
        dept_ids = {}
        for name, location in (("HR","Head Office"),("Finance","Head Office"),
                               ("Sales","West Wing"),("IT","East Wing")):
            cur = db.execute("INSERT INTO departments(name,location) VALUES(?,?)",(name,location))
            dept_ids[name] = cur.lastrowid
        employees = (
            ("EMP-001","Asha Rao","HR","HR Manager",85000,92),
            ("EMP-002","Vikram Singh","Finance","Finance Manager",90000,88),
            ("EMP-003","Meera Patel","Sales","Sales Manager",78000,95),
            ("EMP-004","Leo D'Souza","IT","Developer",65000,84),
        )
        employee_ids = {}
        for code,name,dept,designation,salary,score in employees:
            cur = db.execute(
                "INSERT INTO employees(employee_code,name,department_id,designation,"
                "base_salary,performance_score) VALUES(?,?,?,?,?,?)",
                (code,name,dept_ids[dept],designation,salary,score),
            )
            employee_ids[code] = cur.lastrowid
        hr_password_hash, hr_password_salt = hash_password("hr123")
        db.execute(
            "INSERT INTO users(username,password_hash,salt,role_id,employee_id) "
            "SELECT 'hr',?,?,id,? FROM roles WHERE name='HR Manager'",
            (hr_password_hash, hr_password_salt, employee_ids["EMP-001"]),
        )

        categories = {}
        for name in ("Electronics","Furniture","Stationery"):
            cur = db.execute("INSERT INTO categories(name) VALUES(?)",(name,))
            categories[name] = cur.lastrowid
        supplier_ids = {}
        for code,name in (("SUP-001","Metro Supplies"),("SUP-002","Prime Wholesale")):
            cur = db.execute(
                "INSERT INTO suppliers(supplier_code,name,phone,email) VALUES(?,?,?,?)",
                (code,name,"555-0100",name.lower().replace(" ","")+"@example.com"),
            )
            supplier_ids[code] = cur.lastrowid
        product_ids = {}
        products = (
            ("PRD-001","Laptop","Electronics","SUP-001",55000,42000,12,3),
            ("PRD-002","Office Chair","Furniture","SUP-002",8500,6000,20,5),
            ("PRD-003","Notebook","Stationery","SUP-002",120,70,100,20),
        )
        for sku,name,cat,supplier,price,cost,qty,min_stock in products:
            cur = db.execute(
                "INSERT INTO products(sku,name,category_id,supplier_id,unit_price,"
                "unit_cost,quantity,minimum_stock) VALUES(?,?,?,?,?,?,?,?)",
                (sku,name,categories[cat],supplier_ids[supplier],price,cost,qty,min_stock),
            )
            product_ids[sku] = cur.lastrowid
        customer_ids = {}
        for code,name,category in (
            ("CUS-001","Northwind Pvt Ltd","Corporate"),
            ("CUS-002","Bright Retail","Retail"),
        ):
            cur=db.execute(
                "INSERT INTO customers(customer_code,name,category,phone,email) VALUES(?,?,?,?,?)",
                (code,name,category,"555-0200",name.lower().replace(" ","")+"@example.com"),
            )
            customer_ids[code]=cur.lastrowid
        project_id=db.execute(
            "INSERT INTO projects(project_code,name,manager_employee_id,budget,start_date,end_date)"
            " VALUES(?,?,?,?,date('now'),date('now','+90 days'))",
            ("PROJ-001","ERP Rollout",employee_ids["EMP-003"],500000),
        ).lastrowid
        db.execute("INSERT INTO project_assignments(project_id,employee_id,role) VALUES(?,?,?)",
                   (project_id,employee_ids["EMP-004"],"Developer"))
        db.execute("INSERT INTO tasks(project_id,title,assigned_employee_id,priority,deadline,status,completion_percent)"
                   " VALUES(?,?,?,?,date('now','+30 days'),'In Progress',35)",
                   (project_id,"Configure inventory",employee_ids["EMP-004"],"High"))
        db.execute(
            "INSERT INTO attendance(employee_id,work_date,status,check_in) VALUES(?,?,?,?)",
            (employee_ids["EMP-004"],date.today().isoformat(),"Present","09:00"),
        )
        db.commit()
        return True


def backup_database(source=DB_PATH):
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    target = BACKUP_DIR / f"nexus_erp_{date.today().isoformat()}.db"
    shutil.copy2(source, target)
    return target


def restore_database(source, destination=DB_PATH):
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(source)
    shutil.copy2(source, destination)


def alter_demo_schema(path=DB_PATH):
    with transaction(path) as db:
        columns = {row["name"] for row in db.execute("PRAGMA table_info(users)")}
        if "last_login" not in columns:
            db.execute("ALTER TABLE users ADD COLUMN last_login TEXT")


def drop_temporary_view(path=DB_PATH):
    with transaction(path) as db:
        db.execute("DROP VIEW IF EXISTS inventory_valuation")
