# CyberGuard — Frontend Edits & Review Notes

**Project:** Cybersecurity Incident Reporting & Decision Support System  
**Review requested from:** Makka (Frontend)  
**Scope:** Employee-side frontend changes made during integration and testing.  
**Important:** This is a change log reconstructed from the team's working session, **not an automatically generated `git diff`**. Compare it with the actual code before approving or merging. The Admin Dashboard is not yet completed and is **out of scope**.

## 1. `a_loginpage.py` — Login page, navigation and logout

### A. Centralized employee navigation
**Changed:** Added imports for `create_dashboard`, `create_newincident`, `create_my_reports`, and `create_password`, and added `navigate(win, page)` to destroy the previous page widgets and render the selected page. The `on_navigate` callback is passed into each page.

**Why:** Sidebar links previously did not switch between employee pages as one integrated application. This enables Dashboard ↔ New Incident ↔ My Reports ↔ Password without creating separate root windows.

**Review:** Confirm all page names match the sidebar labels exactly and check behavior on unexpected page names.

### B. Temporary login-to-dashboard navigation
**Changed:** On a successful demo login, the existing window widgets are removed and `create_dashboard(...)` is called with navigation and logout callbacks.

**Why:** Allows end-to-end frontend testing before the database and authentication backend are ready.

**Security caveat:** `username == "mohamed"` and `password == "123456"` are **hardcoded demo credentials**, not production authentication. Replace them during backend integration. Do not mistake frontend checks for secure authentication.

### C. Logout callback
**Changed:** Added:
```python
def logout(win):
    for widget in win.winfo_children():
        widget.destroy()
    create_login_window(win)
```
The callback is supplied as `on_logout=lambda: logout(win)` to employee pages.

**Why:** Clicking Logout should remove the employee interface and display a fresh login screen with empty input fields.

**Review:** This is **frontend logout only**. Session/token invalidation and access control belong to the backend. Tested from Dashboard and subsequently from all four employee pages according to the working session.

### D. Background image resizing fix
**Original approach:** Resize the image once to a fixed `(1280, 720)` and draw it with `canvas.create_image(...)`. Earlier, the resized image was accidentally not used (`ImageTk.PhotoImage(background)` instead of `ImageTk.PhotoImage(image)`).

**Final approach:** Bind the Canvas `<Configure>` event to a `resize_background(event)` function, use `ImageOps.fit(background, (event.width, event.height), method=Image.Resampling.LANCZOS)`, retain the `PhotoImage` on `win.bg_image`, and update a single Canvas image using `canvas.itemconfig(background_id, image=bg_image)`.

**Why:** The fixed-size background left uncovered areas on some Windows DPI/scaling setups. The new approach matches the actual Canvas dimensions and avoids stacking duplicate Canvas images.

**Review:** Verify the indentation keeps the image loading, nested resize function, Canvas binding, logo, and login card inside `create_login_window()`. The final screenshot-based troubleshooting confirmed the indentation was corrected and the user reported the display issue resolved. Scaling values were experimented with (including `0.8` and `1.0`); **check the actual current settings in code**, as their final values have not been independently verified.

## 2. `b_mainlayout.py` — Shared layout / sidebar

**Integration:** The existing `create_layout(..., on_navigate=None, on_logout=None)` callback interface was used. Sidebar navigation is driven by `on_navigate(page)` and Logout by `on_logout`.

**Why:** Keep page switching and Logout consistent across the employee screens.

**Review:** We have **no confirmed source edit to `b_mainlayout.py` itself** in this session. Do not claim that the shared layout was modified unless `git diff` shows it. Verify that the existing Logout button actually uses `command=on_logout`.

## 3. `c_dashboard.py` — Employee Dashboard

### A. Navigation and logout integration
**Changed:** `create_dashboard(win, on_navigate=None, on_logout=None)` accepts both callbacks and forwards them to `create_layout(...)`.

**Why:** Enables sidebar navigation and Logout directly from Dashboard.

### B. “+ Report New Incident” button
**Changed:** Added the button command:
```python
command=lambda: on_navigate("New Incident") if on_navigate else None
```

**Why:** Previously the button was visual only. It now opens the New Incident page. Tested successfully.

### C. Demo counters corrected
**Changed:** The static demo cards were corrected from `My Reports=3, Pending=1, In Progress=1, Resolved=1` to `My Reports=3, Pending=1, In Progress=0, Resolved=2`.

**Why:** Match the three sample report rows currently shown (`1 Pending`, `2 Resolved`, `0 In Progress`).

**Review:** Counters and recent reports are still **hardcoded demo data**. Replace with backend/database data later. The welcome text `Welcome, employee1` was **intentionally left unchanged** pending authenticated-user integration.

### D. Standalone test guard
**Changed:** The local test window is wrapped in:
```python
if __name__ == "__main__":
    app = ctk.CTk()
    create_dashboard(app)
    app.mainloop()
```

**Why:** Importing the page should not launch another application window.

## 4. `d_newincident.py` — New Incident form

### A. Navigation and logout
**Changed:** `create_newincident(win, on_navigate=None, on_logout=None)` forwards the callbacks to `create_layout(...)`.

**Why:** Integrate this page with the shared employee navigation and Logout.

### B. Submit button frontend validation
**Changed:** Added a `submit_incident()` callback, connected via `command=submit_incident`. It reads `incident_type.get()`, `impact.get()`, and `description.get("1.0", "end-1c").strip()`, shows a validation error for missing values, and displays a message that submission will be available after backend integration when values are valid.

**Why:** The Submit button previously had no action; frontend checks now prevent empty descriptions and provide clear demo feedback.

**Review:** This does **not** save a report. It must not claim successful persistence. The existing default Incident Type / Impact Level selections were **intentionally retained at the user's request**. Do not change them to blank defaults. No automatic attack detection is intended.

### C. Standalone test guard
**Changed:** Wrapped standalone window creation in `if __name__ == "__main__":`.

**Why:** Avoid opening a second Tk root on import.

## 5. `e_myreports.py` — My Reports

### A. Navigation and logout
**Changed:** `create_my_reports(win, on_navigate=None, on_logout=None)` forwards both callbacks to `create_layout(...)`.

**Why:** Supports employee page switching and Logout.

### B. Search by ID / incident type
**Changed:** Replaced one-time row rendering with a `display_reports()` function. It clears existing table rows while retaining the header, reads `search_entry.get().strip().lower()`, and displays reports whose ID or Incident Type contains the search text. A `<KeyRelease>` binding refreshes the table.

**Why:** The original search input was decorative and did not filter results.

### C. Status filter
**Changed:** `display_reports()` also compares the selected ComboBox status (`All`, `Pending`, `In Progress`, `Resolved`) with each report's status. The ComboBox `command` triggers a refresh.

**Why:** Make the existing status filter functional; both search and status criteria must match.

### D. Empty results state
**Changed:** Added a `matching_reports` counter and a `No reports found.` label when the filtered result set is empty.

**Why:** Avoid an unexplained blank table. **Verify in current code** whether this last enhancement was implemented; it was instructed but not explicitly tested in the conversation.

### E. Search wording and status color fallback
**Changed/instructed:** Search placeholder should read `Search by ID or incident type...` because demo rows have no Description field. A status color lookup fallback was suggested to avoid `KeyError` for future statuses.

**Review:** Confirm both in the current file. Do not assume a `PRIMARY` color constant exists; use an existing verified theme constant or extend `STATUS_COLORS` to include `In Progress`.

### F. Standalone test guard
**Changed:** Wrapped standalone window creation in `if __name__ == "__main__":`.

**Why:** Avoid an extra window when importing.

**Status:** Search and Status Filter were tested successfully with demo rows. The table is **not connected to the database**.

## 6. `f_password.py` — Password page

### A. Navigation and logout
**Changed:** `create_password(win, username="Employee1", role="Employee", on_navigate=None, on_logout=None)` forwards navigation and logout callbacks to `create_layout(...)`.

**Why:** Allow switching pages and logging out from Password. User reported all employee pages working.

### B. Confirm Password eye button fix
**Original bug:** Confirm eye button called `password(current_entry, current_eye_button)`.

**Changed to:**
```python
command=lambda: password(confirm_entry, confirm_eye_button)
```

**Why:** The third eye button must toggle the Confirm Password field, not Current Password.

### C. Standalone test guard
**Changed:** Wrapped standalone window creation in `if __name__ == "__main__":`.

**Why:** Prevent a second root window on import.

**Review:** The `Update Password` button and the password requirements panel are currently UI-only; no password is changed or stored. Actual password verification, approval workflow, password policy enforcement, and storage belong to the backend. Do not present these as completed.

## 7. Work intentionally deferred

- **Admin Dashboard:** Not finished by frontend team; do not review it as completed.
- **Database integration:** Waiting for the database teammate to finalize the schema.
- **Backend authentication and authorization:** Replace demo credentials and enforce roles/lockout securely.
- **Actual incident submission, live report counts, status updates, password changes, and recovery:** Not implemented end-to-end.
- **Username on welcome screen:** Currently hardcoded; update during authenticated-user integration.
- **Forgot Password:** UI button exists but no complete workflow has been connected.

## 8. Suggested review and tests for Makka

1. Start the app from `a_loginpage.py`; ensure importing page modules does not create extra windows.
2. Log in with **temporary test credentials**; navigate across all four employee pages.
3. Logout from each page; verify the login screen reappears with empty fields.
4. Click Dashboard's `+ Report New Incident` and verify the correct destination.
5. In My Reports, test search for `101`, `Phishing`, and an unmatched term; combine with `Pending`/`Resolved` status filters.
6. Submit New Incident with an empty Description, then a nonempty Description; verify feedback **does not claim data was saved**.
7. Test all three password visibility buttons independently.
8. Verify the Login background covers the Canvas on the target Windows display scaling, and check logo/card alignment.
9. Inspect actual `git diff` for accidental formatting changes, imports, duplicated widgets, and any unrelated edits.
10. Do not merge `__pycache__/`, temporary runner files, credentials, or unfinished backend modules as part of a frontend-only review.

## 9. Git review guidance

Prefer committing the frontend changes and this `edits.md` to a **separate review branch**, then opening a Pull Request for Makka rather than pushing directly to `main`.

Suggested local commands (run in the repository root; check branch and status first):
```bash
git status
git diff -- a_loginpage.py b_mainlayout.py c_dashboard.py d_newincident.py e_myreports.py f_password.py
```

**Accuracy note:** The descriptions above record intended/observed changes from the working session. The actual Git diff is the authoritative source for exactly which lines changed relative to Makka's original code.


12/6/2026

CyberGuard — Frontend Change Log
Update summary (December 2026)
This document summarizes the frontend changes and prototype features completed since the previous team handoff. It is intended to help teammates, especially the frontend owner, review changes before backend integration.
Status note: Most features below are implemented as UI/prototype flows. The frontend has not yet been integrated with the shared SQLite database. Do not treat prototype behavior as production-ready authentication or persistence.

1. Navigation and layout
- Preserved the existing CustomTkinter visual style and shared layout (b_mainlayout.py).
- Connected navigation between employee and admin pages through a_loginpage.py.
- Added an admin sidebar destination for Password Requests.
- Worked on the logout flow so it returns to the login screen.
- Fixed page callback / widget placement issues encountered during development.
Why: Make the existing screens accessible through a consistent interface without redesigning the original layout.
2. Employee pages
- Dashboard (c_dashboard.py): Existing employee landing page included in the navigation flow.
- New Incident (d_newincident.py): Existing incident submission UI included in the navigation flow.
- My Reports (e_myreports.py): Existing employee report-viewing UI included in the navigation flow.
- Password (f_password.py): Existing password-related UI includes a request action for the prototype flow.
Current limitation: These screens still require integration with the shared database and backend services to persist and retrieve real records.
3. Admin pages
- Admin Dashboard (g_admindashboard.py): Connected to the admin navigation flow.
- All Incidents (h_allincidents.py): Implemented a prototype incident list, filtering and status-management interface using sample/in-memory incidents.
- Monthly Report (i_monthlyreport.py): Added a prototype reporting interface using the incident data currently available to the app.
- Password Requests (l_admin_password_requests.py): Added a scrollable admin list of recovery requests with Approve and Reject actions, request statuses, and a generated code shown upon approval.
Why: Complete the admin-facing screens and enable end-to-end UI demonstrations before connecting persistent data.
4. Forgot Password / recovery prototype
Files involved: a_loginpage.py, k_password_requests.py, l_admin_password_requests.py.
- Changed Forgot Password to open a separate CTkToplevel window, leaving the login window in place.
- Added two tabs: Request Recovery and Enter Recovery Code.
- Added a username-based request form with required-field validation.
- Added a shared in-memory request list that the admin page can display.
- Added admin approval/rejection handling.
- On approval, generated a cryptographically random six-digit recovery code using secrets.
- Added a 10-minute expiration and an attempt counter, with a maximum of three attempts in the prototype.
- Added code verification with a hash comparison and success/failure dialogs.
- Fixed an indentation issue that had prevented the Verify Code button from appearing.
- Manually confirmed that the valid-code flow displays “Your recovery code has been verified.”
Why: Demonstrate the employee-to-admin recovery workflow and validate the UI before connecting it to database-backed authentication.
Important security and functional limitations
- Recovery requests and codes are currently stored in memory, so they are not persistent.
- Successful code verification currently displays a confirmation; it does not yet securely reset the account password.
- The recovery code must be consumed after a successful password reset; replay prevention and atomic verification/reset still need implementation.
- Identity verification and a secure code-delivery process must be defined.
- Current login credentials are prototype/hardcoded values and must be replaced by database authentication.
- Any prototype code must be reviewed for race conditions, authorization and error handling before production use.
5. Shared database integration — planned, not completed
A teammate provided a separate SQLite database implementation containing security_system.db, database.py, init_db.py, add_users.py, and security_utils.py.

Team decision: Use the accounts already present in the teammate's database instead of the frontend's temporary mohamed and Admin1 accounts.

Next implementation stages:
1. Connect login and roles to database-backed authentication.
2. Integrate password requests, recovery-code verification and password resets with persistent storage.
3. Persist employee incident submissions, statuses, comments and history.
4. Generate monthly reports and decision-support views from actual stored incidents.
5. Test access control, account lockout, error paths, and data persistence.






12/10/2026

# CyberGuard — Development 

**Project:** Cybersecurity Incident Management & Decision Support System  
**Technology Stack:** Python, CustomTkinter, SQLite  
**Branch:** `refactor/project-structure`  
**Last Updated:** December 10, 2026

## 1. Project Structure

The project was reorganized into three primary application directories:

```text
IS-Project/
├── frontend/
├── backend/
├── database/
├── .vscode/
├── .gitignore
└── CHANGELOG.md
```

The application now uses package-based imports, separating user interface components, business logic, and database operations.

The application can be started from the project root using:

```bash
python -m frontend.a_loginpage
```

## 2. Authentication and Account Management

**Files:** `backend/m_authentication.py`, `frontend/a_loginpage.py`, `frontend/n_manage_accounts.py`

Implemented and tested core authentication functionality:

- User authentication against database-stored password hashes.
- Login input validation and error messages.
- Failed login attempt tracking.
- Account lockout after three unsuccessful attempts.
- Resetting failed attempt counters after successful login.
- Administrative account unlocking.
- Retrieval of employee accounts for the Manage Accounts interface.

**Known limitation:** Some administrative operations rely on the username supplied by the frontend rather than independently verified authorization.

## 3. Database Layer

**Files:** `database/database.py`, `database/init_db.py`

Established shared SQLite database functionality:

- `get_connection()` — manages database connections and transactions.
- `fetch_one()` — retrieves a single record.
- `fetch_all()` — retrieves multiple records.
- `execute()` — runs database modification statements.
- `utc_now()` — generates standardized UTC timestamps.

The active SQLite database is located at:

`database/security_system.db`

Relevant tables include:

- `users`
- `incidents`
- `incident_history`
- `incident_comments`
- `login_attempts`
- `password_requests`
- `recovery_codes`
- `security_audit_log`

The database file is excluded from Git tracking.

## 4. Incident Creation

**Files:** `backend/o_incident_management.py`, `frontend/d_newincident.py`

Integrated the New Incident form with the SQLite database.

The incident creation workflow:

1. An employee selects an attack type.
2. The employee specifies an impact level and description.
3. The frontend invokes `create_incident()`.
4. The backend validates the submitted values and employee account.
5. A new incident record is inserted into SQLite.
6. A success or error message is displayed.

New incidents are initially assigned:

- Status: `Pending`
- Source: `Employee`
- Priority: equal to the selected impact level.

## 5. Employee Incident Reports

**Files:** `backend/o_incident_management.py`, `frontend/e_myreports.py`

Replaced sample incident data with records retrieved through `get_my_incidents()`.

The My Reports interface supports:

- Retrieval of incidents associated with the selected employee username.
- Incident ID, attack type, priority, status, and creation date.
- Searching and filtering displayed incidents.
- Displaying records in descending creation order.

## 6. Administrative Incident Management

**Files:** `backend/o_incident_management.py`, `frontend/h_allincidents.py`

Integrated the All Incidents interface with `get_all_incidents()`.

Administrators can view incident records, including:

- Incident ID
- Reporting employee
- Attack type
- Priority
- Status
- Creation date

Search and filtering functionality was retained.

### Incident Status Updates

Implemented `update_incident_status()` to manage the supported workflow:

`Pending → In Progress → Resolved`

The backend validates the transition and records changes in `incident_history`.

Incident status updates and history inserts use a shared database transaction to maintain consistency.

The separate Incident Timeline interface was removed from scope, while historical database records remain available.

## 7. Monthly Security Report

**Files:** `backend/o_incident_management.py`, `frontend/i_monthlyreport.py`

### Backend

Implemented `get_monthly_report(year, month)`.

The function validates the selected year and month and uses SQL aggregation to retrieve:

- Total incidents created during the selected month.
- Pending incidents.
- In Progress incidents.
- Resolved incidents.
- Incident counts grouped by attack type.
- Incident counts grouped by priority.

Report filtering is based on incident creation timestamps stored in UTC.

### Frontend Integration

Replaced the previous sample-data-based report implementation with live database results.

Added `load_monthly_report()` to:

1. Read the selected month and year.
2. Convert the month name to a numeric value.
3. Call the backend reporting function.
4. Return the resulting report dictionary.

The report display is divided into three update functions:

- `update_statistics(report)`
- `update_attack_analysis(report)`
- `update_recommendations(report)`

A shared `refresh_report()` function retrieves the report and updates all three sections.

Month and year filters now trigger the shared refresh operation.

Removed outdated callback invocations that did not pass the required `report` argument, resolving runtime `TypeError` exceptions.

### Decision Support Recommendations

Retained rule-based DSS recommendations to identify:

- Unresolved high-priority incidents, when the corresponding aggregate is provided.
- Pending incidents requiring follow-up.
- Recurring attack types within the selected month.

The recommendation system uses predefined rules rather than an AI or machine learning model.

### Integration Testing

The reporting backend previously returned four incidents for December 2026. The frontend integration was subsequently corrected and the report values appeared successfully.

The tested reporting workflow demonstrates data retrieval and presentation from SQLite instead of static sample records.

## 8. Security and Repository Management

**Files:** `.gitignore`, `.vscode/launch.json`

Configured repository exclusions for:

- Python cache files.
- Local virtual environments.
- Environment configuration files.
- SQLite database files.
- Private key files.
- `backend/add_users.py`, which contains local test-account setup data.

Configured VS Code to launch the application through its Python module entry point.

## 9. Remaining Work

The following components require completion, review, or end-to-end verification:

- Employee password change requests.
- Administrative approval or rejection of password requests.
- Password recovery code generation and validation.
- Admin comments on incident reports.
- Security audit log coverage.
- Authorization checks for sensitive backend operations.
- Automated tests and edge-case validation.
- Final full-application integration testing.

Some corresponding source files and database tables already exist; their presence does not establish that the entire workflow has been verified.

## 10. Known Limitations

- Authorization is not consistently enforced through a server-side session or trusted identity mechanism.
- The monthly report categorizes incidents created during a month by their current status.
- The year selector currently contains a fixed list of supported years.
- Monthly DSS recommendations depend on predefined thresholds.
- Some screens may still reference sample reports pending full integration verification.
- Automated testing coverage remains limited.

## 11. Verification Commands

Run the following commands from the project root:

```bash
python -m py_compile frontend/i_monthlyreport.py backend/o_incident_management.py
python -m frontend.a_loginpage
```

Verify that the Monthly Report responds to month and year changes, and that the statistics, attack analysis, and DSS recommendations are updated together.

## 12. GitHub Update

Before committing, review the repository state and confirm that sensitive or generated files are not tracked:

```bash
git status
git branch --show-current
git ls-files database/security_system.db backend/add_users.py
```

Stage the intended project changes, review the staged diff, then commit and push to the working branch:

```bash
git add -A
git diff --cached --stat
git diff --cached --check
git commit -m "Document and integrate CyberGuard backend features"
git push -u origin refactor/project-structure
```

**Note:** The changelog documents implementation progress and known limitations; it does not claim that a full security audit or comprehensive automated test suite has been completed.
---

# CyberGuard — Final Development Update
**Date:** December 12, 2026
**Branch:** refactor/project-structure

> This section supersedes older prototype-status notes above.

## 1. Authentication & Password Management
- Integrated SQLite-based login and password hashing.
- Implemented failed-login tracking and account lockout.
- Added administrator account unlocking.
- Implemented direct employee password changes.
- Completed Forgot Password and password recovery.
- Added administrator approval and rejection of recovery requests.
- Implemented six-digit, single-use recovery codes with a 10-minute expiration.
- Fixed an SQL syntax error in the password approval workflow.

## 2. Incident Management
- Connected incident submission to SQLite.
- Implemented employee-specific incident retrieval.
- Added search and status filters.
- Implemented incident status updates:
  Pending -> In Progress -> Resolved.
- Maintained incident history records.
- Added Admin Comments stored in SQLite.
- Enabled employees to view comments on their own incidents.

## 3. Dashboard Integration
- Connected Employee Dashboard to live SQLite data.
- Connected Admin Dashboard to live SQLite data.
- Fixed incorrect Resolved statistics.
- Enabled scrollable incident tables.
- Updated both dashboards to display all relevant incidents.
- Connected admin DSS recommendations to real incident data.

## 4. Monthly Security Report & DSS
- Integrated monthly incident statistics with SQLite.
- Implemented attack-type and priority analysis.
- Added month/year selection and empty-month handling.
- Retained rule-based DSS recommendations.

## 5. Final Functional Testing
All 24 manual functional tests passed:

- Authentication: 6/6 PASS
- Incident Management: 6/6 PASS
- Password Management & Recovery: 7/7 PASS
- Monthly Security Report & DSS: 5/5 PASS

Total: 24/24 PASS.

Python syntax checks and Git whitespace checks also passed.

## 6. Project Cleanup
Removed unused files:
- frontend/sample_reports.py
- frontend/tempCodeRunnerFile.py

Python cache files were cleaned locally and remain ignored by Git.

The local SQLite database and backend/add_users.py remain excluded from GitHub.

## 7. GitHub
Application changes were committed and pushed successfully.

Commit: 022539e
Branch: refactor/project-structure

## 8. Known Limitations
- Some backend authorization checks still rely on usernames supplied by the frontend.
- The application currently uses a local SQLite database.
- Multiple computers cannot automatically synchronize data.
- DSS recommendations are rule-based, not machine-learning predictions.
- Automated security and regression testing remain future improvements.

**Project Status:** Functionally complete for the agreed academic scope, manually tested, and uploaded to GitHub. Not certified for production deployment.
