from database import database as db

ALLOWED_ATTACK_TYPES = {
    "Phishing",
    "Malware",
    "Unauthorized Access",
    "Other"
}

ALLOWED_IMPACT_LEVELS = {
    "Low",
    "Medium",
    "High"
}

#submit function for new incident 
# Test 9
def create_incident(username, attack_type, impact_level, description):
    attack_type = attack_type.strip()
    impact_level = impact_level.strip()
    description = description.strip()

    if attack_type not in ALLOWED_ATTACK_TYPES:
        return False, "Invalid incident type."

    if impact_level not in ALLOWED_IMPACT_LEVELS:
        return False, "Invalid impact level."

    if not description:
        return False, "Incident description is required."

    employee = db.fetch_one(
        """
        SELECT user_id
        FROM users
        WHERE username = ? AND role = ?
        """,
        (username, "Employee")
    )

    if employee is None:
        return False, "Employee account not found."

    db.execute(
        """
        INSERT INTO incidents (
            reported_by,
            attack_type,
            description,
            impact_level,
            priority,
            status,
            source,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            employee["user_id"],
            attack_type,
            description,
            impact_level,
            impact_level,
            "Pending",
            "Employee",
            db.utc_now()
        )
    )

    return True, "Incident submitted successfully."

#each employee can view their own incidents
#Test 11

def get_my_incidents(username):
    employee = db.fetch_one(
        """
        SELECT user_id
        FROM users
        WHERE username = ? AND role = ?
        """,
        (username, "Employee")
    )

    if employee is None:
        return []

    incidents = db.fetch_all(
        """
        SELECT
            incident_id,
            attack_type,
            impact_level,
            priority,
            status,
            description,
            created_at
        FROM incidents
        WHERE reported_by = ?   
        ORDER BY created_at DESC, incident_id DESC
        """,
        (employee["user_id"],)
    )

    return incidents


# function to get all incidents for admin view 
# from incident as i join users as u on i.reported_by = u.user_id= to get the employee username who reported the incident
# Test 12

def get_all_incidents():
    incidents = db.fetch_all(
        """
        SELECT
            i.incident_id,
            u.username AS employee,
            i.attack_type,
            i.priority,
            i.status,
            i.created_at
        FROM incidents AS i
        JOIN users AS u
            ON i.reported_by = u.user_id
        ORDER BY i.created_at DESC, i.incident_id DESC
        """
    )

    return incidents

# Function to update the status of an incident5
# Test 13
# Test 14
# Test 15
# Test 16
ALLOWED_STATUSES = ("Pending", "In Progress", "Resolved")


def update_incident_status(admin_username, incident_id, new_status, note=""):    

    if new_status not in ALLOWED_STATUSES:
        return False, "Invalid incident status."

    with db.get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        admin = conn.execute(     #verifying admin credentials
            """
            SELECT user_id
            FROM users
            WHERE username = ? AND role = 'Admin'
            """,
            (admin_username,)
        ).fetchone()

        if admin is None:
            return False, "Admin account not found."

        incident = conn.execute(    #fetching the current status of the incident to check if the transition is valid
            """
            SELECT status
            FROM incidents
            WHERE incident_id = ?
            """,
            (incident_id,)
        ).fetchone()

        if incident is None:
            return False, "Incident not found."

        old_status = incident["status"]   

        if old_status == new_status:
            return False, "Incident already has this status."

        transitions = {
            "Pending": "In Progress",
            "In Progress": "Resolved"
        }

        if transitions.get(old_status) != new_status:     #compare between the old status and the new status
            return False, "Invalid status transition."

        conn.execute(    #updating the incident status and recording the change in the incident_history table
            """
            UPDATE incidents
            SET status = ?,
                resolved_at = CASE
                    WHEN ? = 'Resolved' THEN ?
                    ELSE NULL
                END,
                resolved_by = CASE
                    WHEN ? = 'Resolved' THEN ?
                    ELSE NULL
                END
            WHERE incident_id = ?
            """,
            (
                new_status,
                new_status, 
                db.utc_now(),
                new_status,
                admin["user_id"],
                incident_id
            )
        )

        conn.execute(         #recording the status change in the incident_history table for audit purposes
            """
            INSERT INTO incident_history (
                incident_id,
                changed_by,
                old_status,
                new_status,
                change_note,
                changed_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                incident_id,
                admin["user_id"],
                old_status,
                new_status,
                note.strip(),
                db.utc_now()
            )
        )

    return True, "Incident status updated successfully."



# Function to get the monthly incident report for a given year and month from data base
#TEST 17


def get_monthly_report(year, month):
    if not isinstance(year, int) or not isinstance(month, int):
        return None, "Year and month must be integers."

    if year < 2000 or year > 9999 or not 1 <= month <= 12:      # year from 2026 to 9999 & month from 1 to 12 
        return None, "Invalid year or month."

    month_start = f"{year:04d}-{month:02d}-01"

    if month == 12:
        next_month = f"{year + 1:04d}-01-01"
    else:
        next_month = f"{year:04d}-{month + 1:02d}-01"

    if year == 9999 and month == 12:
        return None, "Date range is not supported."

    totals = db.fetch_one(   #fetching the total number of incidents  for specified month
        """
        SELECT
            COUNT(*) AS total,
            COUNT(CASE WHEN status = 'Pending' THEN 1 END) AS pending,
            COUNT(CASE WHEN status = 'In Progress' THEN 1 END) AS in_progress,
            COUNT(CASE WHEN status = 'Resolved' THEN 1 END) AS resolved
        FROM incidents
        WHERE created_at >= ? AND created_at < ?
        """,
        (month_start, next_month)
    )

    by_attack = db.fetch_all(   #fetching the number of incidents grouped by attack type for specified month
        """
        SELECT attack_type, COUNT(*) AS total
        FROM incidents
        WHERE created_at >= ? AND created_at < ?            
        GROUP BY attack_type
        ORDER BY total DESC
        """,
        (month_start, next_month)
    )

    by_priority = db.fetch_all(  #fetching the number of incidents grouped by priority for specified month                 
        """
        SELECT priority, COUNT(*) AS total
        FROM incidents
        WHERE created_at >= ? AND created_at < ?
        GROUP BY priority
        ORDER BY total DESC
        """,
        (month_start, next_month)
    )

    return {         #returning the monthly report data as a dictionary containing year, month, totals, by_attack, and by_priority to the frontend for display
        "year": year,
        "month": month,
        "totals": totals,
        "by_attack": by_attack,
        "by_priority": by_priority
    }, None

def add_incident_comment(admin_username, incident_id, comment_text):
    if not isinstance(admin_username, str):
        return False, "Invalid administrator."

    if not isinstance(incident_id, int) or isinstance(incident_id, bool):
        return False, "Invalid incident ID."

    if not isinstance(comment_text, str):
        return False, "Invalid comment."

    admin_username = admin_username.strip()
    comment_text = comment_text.strip()

    if not admin_username:
        return False, "Administrator username is required."

    if not comment_text:
        return False, "Comment cannot be empty."

    if len(comment_text) > 2000:
        return False, "Comment must not exceed 2000 characters."

    if incident_id <= 0:
        return False, "Invalid incident ID."

    with db.get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        admin = conn.execute(
            """
            SELECT user_id
            FROM users
            WHERE username = ?
              AND role = 'Admin'
            """,
            (admin_username,)
        ).fetchone()

        if admin is None:
            return False, "Administrator account not found."

        incident = conn.execute(
            """
            SELECT incident_id
            FROM incidents
            WHERE incident_id = ?
            """,
            (incident_id,)
        ).fetchone()

        if incident is None:
            return False, "Incident not found."

        conn.execute(
            """
            INSERT INTO incident_comments (
                incident_id,
                admin_id,
                comment_text,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                incident_id,
                admin["user_id"],
                comment_text,
                db.utc_now()
            )
        )

    return True, "Comment added successfully."

def get_incident_comments(username, incident_id): 
    if not isinstance(username, str) or not username.strip():
        return [], "Invalid username."

    if (
        not isinstance(incident_id, int)
        or isinstance(incident_id, bool)
        or incident_id <= 0
    ):
        return [], "Invalid incident ID."

    user = db.fetch_one(   
        """
        SELECT user_id, role
        FROM users
        WHERE username = ?
        """,
        (username.strip(),)
    )

    if user is None:
        return [], "User not found."

    incident = db.fetch_one(
        """
        SELECT incident_id, reported_by
        FROM incidents
        WHERE incident_id = ?
        """,
        (incident_id,)
    )

    if incident is None:
        return [], "Incident not found."

    if user["role"] != "Admin":
        if (
            user["role"] != "Employee"
            or incident["reported_by"] != user["user_id"]
        ):
            return [], "Access denied."

    comments = db.fetch_all(
        """
        SELECT
            ic.comment_id,
            ic.incident_id,
            u.username AS admin,
            ic.comment_text,
            ic.created_at
        FROM incident_comments AS ic
        JOIN users AS u
            ON ic.admin_id = u.user_id
        WHERE ic.incident_id = ?
        ORDER BY ic.created_at ASC, ic.comment_id ASC
        """,
        (incident_id,)
    )

    return comments, None