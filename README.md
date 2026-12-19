# 🛡️ CyberGuard
### Cybersecurity Incident Management & Decision Support System

**CyberGuard** is a Python-based desktop application designed to streamline cybersecurity incident reporting, management, monitoring, and decision-making.

The system provides separate interfaces for employees and administrators, allowing organizations to record security incidents, track their resolution, manage account security, and analyze incident trends through a rule-based Decision Support System (DSS).

**Project Type:** University Information Systems Project  
**Status:** Academic Prototype — Functional Testing Completed

---

## 🚀 Key Features

### 🔐 Authentication & Account Security
- Database-backed user authentication.
- Password hashing using `scrypt`.
- Employee and administrator interfaces.
- Account lockout after three failed login attempts.
- Administrator account unlocking.
- Employee password changes with password-policy validation.
- Password recovery through administrator approval.
- Six-digit recovery codes with a 10-minute expiration.
- Single-use recovery codes with limited verification attempts.

### 📝 Incident Reporting & Management

**Employee Features**
- Submit cybersecurity incident reports.
- Select attack type and impact level.
- Track submitted incidents and their statuses.
- Search and filter personal reports.
- View administrator comments.
- Monitor personal incident statistics.

**Administrator Features**
- View and manage reported incidents.
- Search and filter incidents.
- Update incident statuses.
- Add comments to employee reports.
- View incident statistics.
- Manage employee accounts and recovery requests.

**Incident Lifecycle:**

`Pending → In Progress → Resolved`

Status changes are recorded in the database.

### 📊 Decision Support System (DSS)
CyberGuard provides rule-based recommendations using incident data, including:

- Identification of unresolved high-priority incidents.
- Monitoring of pending incidents.
- Identification of recurring attack types.
- Support for incident prioritization.

The DSS uses predefined rules, not machine learning.

### 📈 Monthly Security Reports
- Monthly incident statistics.
- Incident status distribution.
- Attack-type analysis.
- Priority analysis.
- Month and year selection.
- Decision-support recommendations based on incident trends.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| GUI | CustomTkinter, Tkinter |
| Database | SQLite |
| Image Processing | Pillow |
| Password Security | Python `hashlib`, `hmac`, `secrets` |
| Version Control | Git & GitHub |
| Development Environment | Visual Studio Code |

---

## 🏗️ Project Structure

```text
IS-Project/
│
├── frontend/
│   ├── assets/
│   ├── a_loginpage.py
│   ├── b_mainlayout.py
│   ├── c_dashboard.py
│   ├── d_newincident.py
│   ├── e_myreports.py
│   ├── f_password.py
│   ├── g_admindashboard.py
│   ├── h_allincidents.py
│   ├── i_monthlyreport.py
│   ├── l_admin_password_requests.py
│   └── n_manage_accounts.py
│
├── backend/
│   ├── k_password_requests.py
│   ├── m_authentication.py
│   ├── o_incident_management.py
│   └── security_utils.py
│
├── database/
│   ├── database.py
│   └── init_db.py
│
├── .vscode/
├── .gitignore
├── edits.md
└── README.md
```

**Architecture:**
- **Frontend:** User interface and navigation.
- **Backend:** Authentication, business logic, incident processing, and password recovery.
- **Database:** SQLite persistence, schema initialization, and database operations.

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or newer recommended.
- Git.
- A desktop environment supporting Tkinter.

### 1. Clone the Repository

```bash
git clone https://github.com/makkamohamed07/IS-Project.git
cd IS-Project
```

Use the branch containing the latest integrated version if it has not yet been merged into `main`.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install customtkinter pillow
```

SQLite and Tkinter are typically included with standard Python installations. Verify that Tkinter is available in your Python environment.

### 4. Initialize the Database

From the project root:

```bash
python -m database.init_db
```

This creates the required SQLite tables.

**Important:** The local `database/security_system.db` file and local test-account provisioning script are intentionally excluded from GitHub.

A new installation needs administrator and employee accounts to be provisioned securely before login. Database initialization alone does not create usable accounts.

### 5. Run CyberGuard

From the project root:

```bash
python -m frontend.a_loginpage
```

The application opens the CyberGuard Login interface.

---

## 🧪 Functional Testing

The application completed **24 manual functional checks**, covering the main application workflows.

| Test Category | Result |
|---|---|
| Authentication & Navigation | 6/6 Passed |
| Incident Management | 6/6 Passed |
| Password Management & Recovery | 7/7 Passed |
| Monthly Reports & DSS | 5/5 Passed |
| **Total** | **24/24 Passed** |

The checks included successful and unsuccessful login, incident submission, status updates, administrator comments, password recovery, recovery-code expiration and reuse, and monthly reporting.

These results represent manual functional verification rather than comprehensive automated or penetration testing.

---

## 🔒 Security Considerations

CyberGuard implements several security-related controls, including password hashing, failed-login lockout, password validation, recovery-code expiration, and database-backed audit/history records.

**Known limitations:**
- Some sensitive operations still rely on user identity supplied by the frontend rather than an independently authenticated session.
- SQLite is stored locally; separate installations do not automatically synchronize incident data.
- The application has not undergone a comprehensive independent security audit.
- Automated regression and security testing are limited.
- The DSS is rule-based and does not provide predictive machine-learning analysis.

**CyberGuard is an academic prototype and should not be deployed as a production security platform without additional security engineering and testing.**

---

## 📸 Screenshots

Screenshots of the following interfaces can be added to this section:

- Login Page
- Employee Dashboard
- New Incident
- My Reports
- Admin Dashboard
- All Incidents
- Monthly Security Report
- Password Recovery

---

## 👥 Project Team

CyberGuard was developed by a team of five students from the Faculty of Computers and Artificial Intelligence, Benha University.

| Team Member | Role | Responsibilities |
|---|---|---|
| Makka Mohamed Ibrahim | Frontend Developer | GUI Design & Frontend Development |
| Mohamed Ibrahim Mohamed Tawfik | Frontend Developer | GUI Design & Frontend Development |
| Mohamed Ahmed Abdel Latif El-Refai | Backend Developer | Backend Development & System Integration |
| Mohamed Ashraf Ali | Backend Developer | Backend Development & Business Logic |
| Mohamed Ahmed Amer Hegab | Database Developer | Database Design & Management |

### Team Collaboration

The project was developed collaboratively, with responsibilities divided into three main areas:

- **Frontend Team (2 Members):** Designed and implemented the graphical user interface using Python and CustomTkinter.
- **Backend Team (2 Members):** Developed authentication, incident management, password recovery, and application logic.
- **Database Team (1 Member):** Designed and implemented the SQLite database and data management layer.

All five members contributed to the development of the CyberGuard academic project.

### Team Collaboration

The project was developed collaboratively, with responsibilities divided into three main areas:

- **Frontend Team (2 Members):** Designed and implemented the graphical user interface using Python and CustomTkinter.
- **Backend Team (2 Members):** Developed authentication, incident management, password recovery, and application logic.
- **Database Team (1 Member):** Designed and implemented the SQLite database and data management layer.

All five members contributed to the development of the CyberGuard academic project.

### Team Collaboration

The project was developed collaboratively, with responsibilities divided into three main areas:

- **Frontend Team (2 Members):** Designed and implemented the graphical user interface using Python and CustomTkinter.
- **Backend Team (2 Members):** Developed authentication, incident management, password recovery, and application logic.
- **Database Team (1 Member):** Designed and implemented the SQLite database and data management layer.

All five members contributed to the development of the CyberGuard academic project.
---

## 📚 Development History

See [edits.md](edits.md) for implementation updates, integration notes, fixes, and development history.

---

## 🎯 Project Objectives

The project aims to demonstrate:

- Practical Python desktop application development.
- Integration between frontend, backend, and database layers.
- Cybersecurity incident lifecycle management.
- Authentication and account recovery workflows.
- Data-driven security reporting.
- Rule-based decision support for incident prioritization.

---

**CyberGuard — Incident Analysis & Decision Support**  
*Built for educational and cybersecurity learning purposes.*