import customtkinter as ctk
from frontend.b_mainlayout import create_layout, WHITE, MUTED
from backend.m_authentication import get_employee_accounts
from tkinter import dialog, dialog, messagebox
from backend.m_authentication import unlock_employee_direct


def create_manage_accounts(
    win,
    username="user",
    role="Admin",
    on_navigate=None,
    on_logout=None
):
    if role != "Admin":
        raise PermissionError("Admin access required.")

    win.title("Manage Accounts")

    content = create_layout(
        win,
        active_page="Manage Accounts",
        username=username,
        role=role,
        on_navigate=on_navigate,
        on_logout=on_logout
    )

    ctk.CTkLabel(
        content,
        text="Manage Accounts",
        font=("Segoe UI", 30, "bold"),
        text_color=WHITE
    ).pack(anchor="w", pady=(5, 10))

    ctk.CTkLabel(
        content,
        text="Manage employee accounts and unlock locked users.",
        font=("Segoe UI", 16),
        text_color=MUTED
    ).pack(anchor="w")

    
    

    def submit_unlock():
            admin_password = password_entry.get()
            password_entry.delete(0, "end")

            if not admin_password:
                messagebox.showwarning(
                    "Missing Password",
                    "Please enter your Admin password.",
                    parent=dialog
                )
                return

            try:
                success, message = unlock_user(
                    username,
                    admin_password,
                    target_username
                )
            except Exception:
                messagebox.showerror(
                    "Unlock Error",
                    "Unable to unlock the account.",
                    parent=dialog
                )
                return
            finally:
                admin_password = None

            if success:
                messagebox.showinfo(
                    "Success",
                    message,
                    parent=dialog
                )
                dialog.destroy()
            else:
                messagebox.showerror(
                    "Unlock Failed",
                    message,
                    parent=dialog
                )

            ctk.CTkButton(
            dialog,
            text="Confirm Unlock",
            width=200,
            height=40,
            command=submit_unlock
        ).pack(pady=10)


    def unlock_account(target_username):
        try:
            success, message = unlock_employee_direct(target_username)

            if success:
                messagebox.showinfo("Success", message)
                on_navigate("Manage Accounts")
            else:
                messagebox.showerror("Unlock Failed", message)

        except Exception:
            messagebox.showerror(
                "Error",
                "Unable to unlock the account."
            )
   

    employees = get_employee_accounts()

    table_frame = ctk.CTkScrollableFrame(
        content,
        fg_color="#132030",
        corner_radius=10,
        border_width=2,
        border_color="#2869A5"
    )
    table_frame.pack(fill="both", expand=True, pady=20)

    headers = ["Username", "Full Name", "Status", "Failed Attempts", "Action"]

    for col, heading in enumerate(headers):
        ctk.CTkLabel(
            table_frame,
            text=heading,
            font=("Segoe UI", 16, "bold"),
            text_color=WHITE,
            width=170
        ).grid(row=0, column=col, padx=10, pady=15)

    for row_index, employee in enumerate(employees, start=1):
        status = "Locked" if employee["is_locked"] else "Active"

        values = [
            employee["username"],
            employee["full_name"],
            status,
            str(employee["failed_attempts"])
        ]

        
        is_locked = bool(employee["is_locked"])

        unlock_button = ctk.CTkButton(
            table_frame,
            text="Unlock" if is_locked else "Active",
            width=100,
            height=32,
            fg_color="#C83D4B" if is_locked else "#269B55",
            state="normal" if is_locked else "disabled",
            command=lambda target=employee["username"]: unlock_account(target)
        )

        unlock_button.grid(
            row=row_index,
            column=4,
            padx=10,
            pady=12
        )


        for col, value in enumerate(values):
            ctk.CTkLabel(
                table_frame,
                text=value,
                font=("Segoe UI", 15),
                text_color="#C83D4B" if col == 2 and status == "Locked" else WHITE,
                width=170
            ).grid(
                row=row_index,
                column=col,
                padx=10,
                pady=12
            )
