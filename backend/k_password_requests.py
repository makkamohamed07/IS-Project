from datetime import datetime, timedelta
import secrets
import hashlib

password_requests = []

def submit_password_request(username):
    for request in password_requests:
        if request["username"] == username and request["status"] == "Pending":
            return False

    password_requests.append({
        "id": len(password_requests) + 1,
        "username": username,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "status": "Pending"
    })

    return True


def get_password_requests():
    return password_requests



def update_request_status(request_id, new_status):
    if new_status not in ["Approved", "Rejected"]:
        return False

    for request in password_requests:
        if (
            request["id"] == request_id
            and request["status"] == "Pending"
        ):
            request["status"] = new_status

            if new_status == "Approved":
                code = f"{secrets.randbelow(1000000):06d}"

                request["code_hash"] = hashlib.sha256(
                    code.encode()
                ).hexdigest()

                request["expires_at"] = (
                    datetime.now() + timedelta(minutes=10)
                )

                request["attempts"] = 0

                return code

            return True

    return False

def verify_recovery_code(username, code):
    for request in reversed(password_requests):
        if request["username"] != username:
            continue

        if request["status"] != "Approved":
            return False

        if datetime.now() > request["expires_at"]:
            request["status"] = "Expired"
            return False

        if request["attempts"] >= 3:
            request["status"] = "Locked"
            return False

        request["attempts"] += 1

        entered_hash = hashlib.sha256(
            code.encode()
        ).hexdigest()

        if secrets.compare_digest(
            entered_hash,
            request["code_hash"]
        ):
            return True

        if request["attempts"] >= 3:
            request["status"] = "Locked"

        return False

    return False

