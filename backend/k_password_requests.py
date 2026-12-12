from datetime import datetime, timedelta, timezone
import secrets
import hashlib
from database import database as db
from .security_utils import hash_password, verify_password


#Test 18
def submit_password_request(username, request_type="Reset"):
    if not isinstance(username, str):
        return False

    username = username.strip()

    if not username or request_type != "Reset":
        return False

    with db.get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(
            """
            SELECT user_id
            FROM users
            WHERE username = ?
              AND role = 'Employee'
            """,
            (username,)
        ).fetchone()

        if user is None:
            return False

        existing_request = conn.execute(
            """
            SELECT
                pr.request_id,
                pr.status,
                rc.expires_at,
                rc.is_used,
                rc.failed_attempts
            FROM password_requests AS pr
            LEFT JOIN recovery_codes AS rc
                ON rc.request_id = pr.request_id
            WHERE pr.user_id = ?
              AND pr.request_type = 'Reset'
              AND pr.status IN ('Pending', 'Approved')
            ORDER BY pr.request_id DESC, rc.recovery_id DESC
            LIMIT 1
            """,
            (user["user_id"],)
        ).fetchone()

        if existing_request:
            if existing_request["status"] == "Pending":
                return False

            if (
                existing_request["expires_at"] is not None
                and existing_request["is_used"] == 0
                and existing_request["failed_attempts"] < 3
                and existing_request["expires_at"] > db.utc_now()
            ):
                return False
        conn.execute(
            """
            INSERT INTO password_requests (
                user_id,
                request_type,
                status,
                created_at
            )
            VALUES (?, 'Reset', 'Pending', ?)
            """,
            (
                user["user_id"],
                db.utc_now()
            )
        )

    return True

def get_password_requests():     # to fetch all the password requests from the sqlite  and return them as a list of dictionaries
    requests = db.fetch_all(
        """
        SELECT
            pr.request_id AS id,
            u.username,
            pr.created_at AS date,
            pr.status,
            pr.request_type
        FROM password_requests AS pr
        JOIN users AS u
            ON pr.user_id = u.user_id
        ORDER BY pr.created_at DESC, pr.request_id DESC
        """
    )

    return requests



def update_request_status(request_id, new_status, admin_username=None):   # to update the status of a password request in the sqlite database and return a recovery code if the request is approved
    if new_status not in ("Approved", "Rejected"):     # Check if the new status is valid
        return False

    if not admin_username:                             # Check if the admin username is provided
        return False

    with db.get_connection() as conn:                 # create a connection to the database
        conn.execute("BEGIN IMMEDIATE")

        admin = conn.execute(                         # check if the admin user exists in the database and has the role of 'Admin'
            """
            SELECT user_id
            FROM users
            WHERE username = ? AND role = 'Admin'
            """,
            (admin_username,)
        ).fetchone()

        if admin is None:
            return False

        request = conn.execute(                            # check if the password request exists in the database and has a status of 'Pending'
            """
            SELECT request_id, user_id, request_type
            FROM password_requests
            WHERE request_id = ? AND status = 'Pending'
            """,
            (request_id,)
        ).fetchone()

        if request is None:
            return False

        now = db.utc_now()

        conn.execute(                     # update the status of the password request in the database with the new status, admin user_id and current timestamp
            """
            UPDATE password_requests
            SET status = ?,
                reviewed_by = ?,
                reviewed_at = ?
            WHERE request_id = ?
            """,
            (new_status, admin["user_id"], now, request_id)
        )

        code = None

        if new_status == "Approved" and request["request_type"] == "Reset":

            conn.execute(
                """
                UPDATE recovery_codes
                SET is_used = 1
                WHERE request_id IN (
                    SELECT request_id
                    FROM password_requests
                    WHERE user_id = ?
                      AND request_type = 'Reset'
                      AND request_id != ?
                )
                AND is_used = 0
                """,
                (request["user_id"], request_id)
            )

            code = f"{secrets.randbelow(1000000):06d}"

            code_hash = hashlib.sha256(
                code.encode("utf-8")
            ).hexdigest()

            expires_at = (
                datetime.now(timezone.utc) + timedelta(minutes=10)
            ).strftime("%Y-%m-%d %H:%M:%S")

            conn.execute(
                """
                INSERT INTO recovery_codes (
                    request_id,
                    code_hash,
                    expires_at,
                    created_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (request_id, code_hash, expires_at, now)
            )

        conn.execute(      # insert  entry into the security_audit_log table in the database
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
                admin["user_id"],
                request["user_id"],
                "PASSWORD_REQUEST_REVIEW",
                f"Request {request_id}: {new_status}",
                now
            )
        )

    return code if new_status == "Approved" else True

def verify_recovery_code(username, code):
    if not isinstance(username, str) or not isinstance(code, str):
        return False

    username = username.strip()

    if not username or len(code) != 6 or not code.isascii() or not code.isdigit():
        return False

    with db.get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        recovery = conn.execute(
            """
            SELECT
                rc.recovery_id,
                rc.code_hash,
                rc.expires_at,
                rc.is_used,
                rc.failed_attempts
            FROM recovery_codes AS rc
            JOIN password_requests AS pr
                ON rc.request_id = pr.request_id
            JOIN users AS u
                ON pr.user_id = u.user_id
            WHERE u.username = ?
              AND pr.request_type = 'Reset'
              AND pr.status = 'Approved'
            ORDER BY rc.recovery_id DESC
            LIMIT 1
            """,
            (username,)
        ).fetchone()

        if recovery is None:
            return False

        if recovery["is_used"]:
            return False

        if recovery["failed_attempts"] >= 3:
            return False

        expires_at = datetime.strptime(
            recovery["expires_at"],
            "%Y-%m-%d %H:%M:%S"
        )

        if datetime.utcnow() >= expires_at:
            return False

        entered_hash = hashlib.sha256(
            code.encode("utf-8")
        ).hexdigest()

        if not secrets.compare_digest(
            entered_hash,
            recovery["code_hash"]
        ):
            conn.execute(
                """
                UPDATE recovery_codes
                SET failed_attempts = failed_attempts + 1
                WHERE recovery_id = ?
                """,
                (recovery["recovery_id"],)
            )

            return False

        return True

def reset_password(username, code, new_password):
    if not all(isinstance(v, str) for v in (username, code, new_password)):
        return False, "Invalid input."

    username = username.strip()

    if not username or len(code) != 6 or not code.isascii() or not code.isdigit():
        return False, "Invalid recovery information."

    if len(new_password) < 8:
        return False, "Password must be at least 8 characters."

    if not any(c.isupper() for c in new_password):
        return False, "Password must contain an uppercase letter."

    if not any(c.islower() for c in new_password):
        return False, "Password must contain a lowercase letter."

    if not any(c.isdigit() for c in new_password):
        return False, "Password must contain a number."

    if not any(not c.isalnum() for c in new_password):
        return False, "Password must contain a special character."

    with db.get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        recovery = conn.execute(
            """
            SELECT
                rc.recovery_id,
                rc.code_hash,
                rc.expires_at,
                rc.is_used,
                rc.failed_attempts,
                pr.request_id,
                u.user_id,
                u.password_hash
            FROM recovery_codes AS rc
            JOIN password_requests AS pr
                ON rc.request_id = pr.request_id
            JOIN users AS u
                ON pr.user_id = u.user_id
            WHERE u.username = ?
              AND pr.request_type = 'Reset'
              AND pr.status = 'Approved'
            ORDER BY rc.recovery_id DESC
            LIMIT 1
            """,
            (username,)
        ).fetchone()

        if recovery is None:
            return False, "Invalid or expired recovery code."

        if recovery["is_used"] or recovery["failed_attempts"] >= 3:
            return False, "Invalid or expired recovery code."

        if db.utc_now() >= recovery["expires_at"]:
            return False, "Recovery code has expired."

        entered_hash = hashlib.sha256(
            code.encode("utf-8")
        ).hexdigest()

        if not secrets.compare_digest(
            entered_hash,
            recovery["code_hash"]
        ):
            conn.execute(
                """
                UPDATE recovery_codes
                SET failed_attempts = failed_attempts + 1
                WHERE recovery_id = ?
                """,
                (recovery["recovery_id"],)
            )

            return False, "Invalid recovery code."

        if verify_password(new_password, recovery["password_hash"]):
            return False, "New password must be different from the old password."

        new_hash = hash_password(new_password)
        now = db.utc_now()

        conn.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE user_id = ?
            """,
            (new_hash, recovery["user_id"])
        )

        conn.execute(
            """
            UPDATE recovery_codes
            SET is_used = 1,
                used_at = ?
            WHERE recovery_id = ?
            """,
            (now, recovery["recovery_id"])
        )

        conn.execute(
            """
            UPDATE password_requests
            SET status = 'Completed',
                completed_at = ?
            WHERE request_id = ?
            """,
            (now, recovery["request_id"])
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
                recovery["user_id"],
                recovery["user_id"],
                "PASSWORD_RESET_COMPLETED",
                "Password reset completed using a recovery code.",
                now
            )
        )

    return True, "Password reset successfully."