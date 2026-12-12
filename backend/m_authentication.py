from database import database as db
from .security_utils import verify_password, hash_password
 
def authenticate_user(username, password):
    user = db.fetch_one(
        """
        SELECT user_id, username, password_hash, role,        
               is_locked, failed_attempts
        FROM users
        WHERE username = ?
        """,
        (username,)
    )

    if user is None:
        return None, "Invalid username or password."

    if user["is_locked"]:
        return None, "Your account is locked. Contact Admin."

    if not verify_password(password, user["password_hash"]):
        attempts = user["failed_attempts"] + 1
        locked = 1 if attempts >= 3 else 0

        db.execute(
            """
            UPDATE users
            SET failed_attempts = ?, is_locked = ?
            WHERE user_id = ?
            """,
            (attempts, locked, user["user_id"])
        )

        if locked:
            return None, "Account locked after 3 failed attempts."

        return None, "Invalid username or password."

    db.execute(
        """
        UPDATE users
        SET failed_attempts = 0,
            last_login_at = ?
        WHERE user_id = ?
        """,
        (db.utc_now(), user["user_id"])
    )

    return {
        "username": user["username"],
        "role": user["role"]
    }, None

def unlock_user(admin_username, admin_password, target_username):
    admin = db.fetch_one(
    """
    SELECT user_id, password_hash, role, is_locked
    FROM users
    WHERE username = ?
    """,
    (admin_username,)
)

    if admin is None or admin["role"] != "Admin" or admin["is_locked"]:
     return False, "Admin authorization required."

    if not verify_password(admin_password, admin["password_hash"]):
     return False, "Admin authorization required."
    target = db.fetch_one(
        "SELECT user_id FROM users WHERE username = ?",   # 4. Finding the Target User
        (target_username,)
    )

    if target is None:
        return False, "User not found."

    db.execute(           # 5. Unlocking the Account
        """
        UPDATE users
        SET is_locked = 0, failed_attempts = 0        
        WHERE user_id = ?    
        """,
        (target["user_id"],)
    )

    return True, "Account unlocked successfully."

def get_employee_accounts():
    return db.fetch_all(
        """
        SELECT username, full_name, is_locked, failed_attempts
        FROM users
        WHERE role = ?
        ORDER BY username
        """,
        ("Employee",)
    )

def unlock_employee_direct(target_username):
    target = db.fetch_one(
        "SELECT user_id, role FROM users WHERE username = ?",
        (target_username,)
    )

    if target is None:
        return False, "User not found."

    if target["role"] != "Employee":
        return False, "Only employee accounts can be unlocked."

    db.execute(
        """
        UPDATE users
        SET is_locked = 0, failed_attempts = 0
        WHERE user_id = ?
        """,
        (target["user_id"],)
    )

    return True, "Account unlocked successfully."


def change_password(username, current_password, new_password):
    if not all(isinstance(value, str) for value in (
        username, current_password, new_password
    )):
        return False, "Invalid input."

    username = username.strip()

    if not username or not current_password or not new_password:
        return False, "All password fields are required."

    if len(new_password) < 8:
        return False, "Password must contain at least 8 characters."

    if not any(char.isupper() for char in new_password):
        return False, "Password must contain an uppercase letter."

    if not any(char.islower() for char in new_password):
        return False, "Password must contain a lowercase letter."

    if not any(char.isdigit() for char in new_password):
        return False, "Password must contain a number."

    if not any(not char.isalnum() for char in new_password):
        return False, "Password must contain a special character."

    with db.get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(
            """
            SELECT user_id, password_hash, is_locked
            FROM users
            WHERE username = ?
              AND role = 'Employee'
            """,
            (username,)
        ).fetchone()

        if user is None:
            return False, "Employee account not found."

        if user["is_locked"]:
            return False, "Account is locked."

        if not verify_password(
            current_password,
            user["password_hash"]
        ):
            return False, "Current password is incorrect."

        if verify_password(
            new_password,
            user["password_hash"]
        ):
            return False, "New password must be different."

        new_hash = hash_password(new_password)
        now = db.utc_now()

        conn.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE user_id = ?
            """,
            (new_hash, user["user_id"])
        )

        conn.execute(
            """
            INSERT INTO security_audit_log (
                actor_user_id,
                target_user_id,
                action_type,
                details,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user["user_id"],
                user["user_id"],
                "PASSWORD_CHANGED",
                "Password changed using current password.",
                now
            )
        )

    return True, "Password changed successfully."