from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "nexus_erp.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
EXPORT_DIR = BASE_DIR / "exports"
REPORT_DIR = BASE_DIR / "reports"
BACKUP_DIR = BASE_DIR / "exports" / "backups"
ROLES = ("Admin", "HR Manager", "Finance Manager", "Sales Manager", "Employee")
