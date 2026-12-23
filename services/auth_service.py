from datetime import datetime

from config import DB_PATH
from database.connection import transaction
from utils.security import verify_password
from utils.exceptions import AuthenticationError


def login(username, password, path=DB_PATH):
    with transaction(path) as db:
        row = db.execute(
            "SELECT u.*,r.name AS role FROM users u "
            "JOIN roles r ON r.id=u.role_id WHERE u.username=? AND u.active=1",
            (username,),
        ).fetchone()
        if not row or not verify_password(password, row["password_hash"], row["salt"]):
            db.execute(
                "INSERT INTO activity_logs(action,result,details) VALUES(?,?,?)",
                ("login","failed",f"username={username}"),
            )
            raise AuthenticationError("Invalid username or password.")
        db.execute(
            "UPDATE users SET last_login=? WHERE id=?", (datetime.now().isoformat(),row["id"])
        )
        db.execute(
            "INSERT INTO activity_logs(user_id,action,result,details) "
            "VALUES(?,?,?,?)",
            (row["id"],"login","success","Local console login"),
        )
        return dict(row)


def change_password(user_id, old_password, new_password, path=DB_PATH):
    with transaction(path) as db:
        row = db.execute("SELECT * FROM users WHERE id=?",(user_id,)).fetchone()
        if not row or not verify_password(old_password,row["password_hash"],row["salt"]):
            raise AuthenticationError("Current password is incorrect.")
        if len(new_password) < 6:
            raise AuthenticationError("New password must contain at least 6 characters.")
        digest,salt = __import__("utils.security",fromlist=["hash_password"]).hash_password(new_password)
        db.execute("UPDATE users SET password_hash=?,salt=? WHERE id=?",(digest,salt,user_id))
