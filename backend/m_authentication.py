from database import database as db
from .security_utils import verify_password, hash_password
 
def authenticate_user(username, password):    # to take user name and password and check them from sqlite 
    user = db.fetch_one(                       # to return one record 
        """
        SELECT user_id, username, password_hash, role,        
               is_locked, failed_attempts
        FROM users
        WHERE username = ?
        """,
        (username,)                             # to create a single tuple element  
    )

    if user is None:                            # to check if the exists and its status 
        return None, "Invalid username or password."

    if user["is_locked"]:
        return None, "Your account is locked. Contact Admin."

    

    if not verify_password(password, user["password_hash"]):   # check Password Verification & Failed Attempts
        attempts = user["failed_attempts"] + 1                 # if user enter wrong password, failed attemps increase 
        locked = 1 if attempts >= 3 else 0                     # the account locked ig the user enter a wrong password 3 times

        db.execute(                                            # to update the user and status of the account 
            """
            UPDATE users
            SET failed_attempts = ?, is_locked = ?
            WHERE user_id = ?
            """,
            (attempts, locked, user["user_id"])
        )

        if locked:                                           # to rerurn the error message 
            return None, "Account locked after 3 failed attempts."

        return None, "Invalid username or password."
    
# succesful login           
    db.execute(                                            # to reset the failed attempts and return the recent time                                                               
        """
        UPDATE users
        SET failed_attempts = 0,
            last_login_at = ?
        WHERE user_id = ?
        """,
        (db.utc_now(), user["user_id"])
    )

    return {                            # ro return the user details after successful login
        "username": user["username"],
        "role": user["role"]
    }, None

def unlock_user(admin_username, admin_password, target_username):    # to unlock the user account by admin 
    admin = db.fetch_one(
    """
    SELECT user_id, password_hash, role, is_locked
    FROM users
    WHERE username = ?
    """,
    (admin_username,)
)

    if admin is None or admin["role"] != "Admin" or admin["is_locked"]: # to check if the user exist , is a admin 
     return False, "Admin authorization required."

    if not verify_password(admin_password, admin["password_hash"]): # to check that the entered password is simillar to the hash value in data base 
     return False, "Admin authorization required."
    target = db.fetch_one(
        "SELECT user_id FROM users WHERE username = ?",   # 4. Finding the Target User
        (target_username,)
    )

    if target is None:                       # if the user does not exist in the database, return an error message
        return False, "User not found."

    db.execute(           # 5. Unlocking the Account
        """
        UPDATE users
        SET is_locked = 0, failed_attempts = 0        
        WHERE user_id = ?    
        """,
        (target["user_id"],)
    )

    return True, "Account unlocked successfully."           # account unlocked

def get_employee_accounts():       # to get all employee accounts
    return db.fetch_all(        # to get all records in a list form 
        """
        SELECT username, full_name, is_locked, failed_attempts
        FROM users
        WHERE role = ?
        ORDER BY username
        """,
        ("Employee",)
    )

def unlock_employee_direct(target_username):       # to unlock the target user 
    target = db.fetch_one(            # to select the target user from users list
        "SELECT user_id, role FROM users WHERE username = ?",
        (target_username,)
    )

    if target is None:             # check the user is exist
        return False, "User not found."

    if target["role"] != "Employee":  
        return False, "Only employee accounts can be unlocked."

    db.execute(              # update the status of the users
        """
        UPDATE users
        SET is_locked = 0, failed_attempts = 0
        WHERE user_id = ?
        """,
        (target["user_id"],)
    )

    return True, "Account unlocked successfully."


def change_password(username, current_password, new_password):  
    if not all(isinstance(value, str) for value in (    # to check the value of the parameters is string 
        username, current_password, new_password
    )):
        return False, "Invalid input."

    username = username.strip()

    if not username or not current_password or not new_password:  # to check that all fields has data 
        return False, "All password fields are required."

    if len(new_password) < 8:  #check password is less than 8 words
        return False, "Password must contain at least 8 characters."

    if not any(char.isupper() for char in new_password):   #Check an upper case 
        return False, "Password must contain an uppercase letter."

    if not any(char.islower() for char in new_password):    # check a lower case
        return False, "Password must contain a lowercase letter."

    if not any(char.isdigit() for char in new_password):   #check for  numbers
        return False, "Password must contain a number."

    if not any(not char.isalnum() for char in new_password):  #check for special chracter
        return False, "Password must contain a special character."

    with db.get_connection() as conn:   # data base transaction & password verification 
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(         # serach for the employee account 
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

        if not verify_password(     # to check that current password is correct
            current_password,
            user["password_hash"]
        ):
            return False, "Current password is incorrect."

        if verify_password(        # make sure that new password is different
            new_password, 
            user["password_hash"]
        ):
            return False, "New password must be different."

        new_hash = hash_password(new_password)    # change the password to hash value
        now = db.utc_now()

        conn.execute(          # update the password user in the data base
            """
            UPDATE users
            SET password_hash = ?
            WHERE user_id = ?
            """,
            (new_hash, user["user_id"])     
        )

        conn.execute(        # save the data in the audit log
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