# NEXUS ERP

A local, menu-driven Python and SQLite ERP application.

## Run

```powershell
python -m pip install -r requirements.txt
python main.py
```

This opens the NEXUS ERP desktop window. Use the login screen to access the dashboard,
employee/customer/product tables, sales workflow, payroll, reports, and database backup.

On first run, the application creates `database/nexus_erp.db`, demo data, and an `admin` account.
The first-run password is printed by the application and is `admin123` unless already initialized.

## Default accounts

The demo adds an `hr` account with password `hr123`. The admin account is `admin` / `admin123`.

## Features

- Role-aware local authentication and password hashing
- Employees, departments, customers, suppliers, inventory, sales, purchases, payroll, projects
- Transaction-safe sales, payments, purchase receipts, and payroll
- 24-table SQLite schema with constraints, indexes, foreign keys, and views
- 15 advanced business reports
- CSV/JSON exports and optional Matplotlib chart output
- Database backup and restore through menu and setup functions

## Tests

```powershell
python -m unittest discover -s tests -t .
```
