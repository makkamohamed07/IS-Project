import customtkinter as ctk
from frontend.b_mainlayout import *
from backend.k_password_requests import get_password_requests, update_request_status
from tkinter import messagebox

def create_admin_password_requests(win, username="user", role="Admin",
                                   on_navigate=None, on_logout=None):

    win.title("CyberGuard - Password Requests")

    content = create_layout(
        win,
        active_page="Password Requests",
        username=username,
        role=role,
        on_navigate=on_navigate,
        on_logout=on_logout
    )

    title = ctk.CTkLabel(
        content,
        text="Password Change Requests",
        font=("Segoe UI", 28, "bold"),
        text_color=WHITE
    )
    title.pack(anchor="w", pady=(10, 5))

    subtitle = ctk.CTkLabel(
        content,
        text="Review and manage employee password change requests.",
        font=("Segoe UI", 14),
        text_color=MUTED
    )
    subtitle.pack(anchor="w", pady=(0, 20))

    requests_frame = ctk.CTkScrollableFrame(
        content,
        fg_color=CARD,
        corner_radius=12
    )
    requests_frame.pack(fill="both", expand=True)

    def refresh_requests():
        for widget in requests_frame.winfo_children():
            widget.destroy()

        requests = get_password_requests()

        if not requests:
            ctk.CTkLabel(
                requests_frame,
                text="No password change requests found.",
                font=("Segoe UI", 15),
                text_color=MUTED
            ).pack(pady=30)
            return

        for request in requests:
            row = ctk.CTkFrame(
                requests_frame,
                fg_color=CARD_HOVER,
                corner_radius=8
            )
            row.pack(fill="x", padx=10, pady=6)

            ctk.CTkLabel(
                row,
                text=request["username"],
                width=150,
                text_color=WHITE
            ).pack(side="left", padx=10, pady=15)

            ctk.CTkLabel(
                row,
                text=request["date"],
                width=160,
                text_color=TEXT
            ).pack(side="left", padx=5)

            ctk.CTkLabel(
                row,
                text=request["status"],
                width=100,
                text_color=WARNING if request["status"] == "Pending" else SUCCESS
            ).pack(side="left", padx=5)

            if request["status"] == "Pending":
                ctk.CTkButton(
                    row,
                    text="Approve",
                    width=100,
                    fg_color=SUCCESS,
                    command=lambda rid=request["id"]: change_request(rid, "Approved")
                ).pack(side="left", padx=5)

                ctk.CTkButton(
                    row,
                    text="Reject",
                    width=100,
                    fg_color=PRIORITY_COLORS["High"],
                    command=lambda rid=request["id"]: change_request(rid, "Rejected")
                ).pack(side="left", padx=5)


    def change_request(request_id, status):
        print(
            f"[DEBUG] Button clicked: "
            f"request_id={request_id}, status={status}"
        )

        if role != "Admin":
            messagebox.showerror(
                "Access Denied",
                "Only administrators can review password requests."
            )
            return

        try:
            result = update_request_status(
                request_id,
                status,
                admin_username=username
            )

            print(f"[DEBUG] Backend success: {bool(result)}")

        except Exception as error:
            print(
                f"[ERROR] {type(error).__name__}: {error}"
            )

            messagebox.showerror(
                "Approval Error",
                "Unable to process the request. Check the terminal."
            )
            return

        if not result:
            messagebox.showerror(
                "Error",
                "Unable to update the request."
            )
            return

        if status == "Approved":
            messagebox.showinfo(
                "Recovery Code Generated",
                f"Recovery Code: {result}\n\n"
                "This code expires in 10 minutes.\n"
                "Verify the employee's identity before sharing it."
            )

        elif status == "Rejected":
            messagebox.showinfo(
                "Request Rejected",
                "The password recovery request has been rejected."
            )

        refresh_requests()  # Refresh the list of requests after a change

    refresh_requests()    # Refresh the list of requests when the page is first loaded