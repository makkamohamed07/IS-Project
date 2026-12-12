import customtkinter as ctk
from tkinter import messagebox

from frontend.b_mainlayout import *
from backend.o_incident_management import (
    get_all_incidents,
    update_incident_status,
    add_incident_comment
)



def create_allincidents(win, username="user", role="Admin",
                        on_navigate=None, on_logout=None):

    win.title("CyberGuard - All Incidents")

    content = create_layout(
        win,
        active_page="All Incidents",
        username=username,
        role=role,
        on_navigate=on_navigate,
        on_logout=on_logout
    )

    title = ctk.CTkLabel(
        content,
        text="All Incidents",
        font=("Segoe UI", 28, "bold"),
        text_color=WHITE
    )
    title.pack(anchor="w", pady=(10, 5))

    subtitle = ctk.CTkLabel(
        content,
        text="View and manage all reported security incidents.",
        font=("Segoe UI", 14),
        text_color=MUTED
    )
    subtitle.pack(anchor="w", pady=(0, 20))
    search_entry = ctk.CTkEntry(
        content,
        placeholder_text="Search by ID, Employee or Attack Type...",
        width=450,
        height=40,
        font=("Segoe UI", 14),
        fg_color=SECONDARY,
        border_color=BORDER,
        text_color=WHITE
    )
    search_entry.pack(anchor="w", pady=(0, 15))


    filters_frame = ctk.CTkFrame(content, fg_color="transparent")
    filters_frame.pack(fill="x", pady=(0, 15))

    status_filter = ctk.CTkOptionMenu(
        filters_frame,
        values=["All Status", "Pending", "In Progress", "Resolved"],
        width=180,
        height=38,
        fg_color=SECONDARY,
        button_color=PRIMARY,
        button_hover_color=PRIMARY_HOVER
    )
    status_filter.pack(side="left", padx=(0, 15))

    priority_filter = ctk.CTkOptionMenu(
        filters_frame,
        values=["All Priorities", "High", "Medium", "Low"],
        width=180,
        height=38,
        fg_color=SECONDARY,
        button_color=PRIMARY,
        button_hover_color=PRIMARY_HOVER
    )
    priority_filter.pack(side="left")


    incidents_frame = ctk.CTkFrame(
        content,
        fg_color=CARD,
        corner_radius=12
    )
    incidents_frame.pack(fill="both", expand=True)

    
    columns = ["ID", "Employee", "Attack Type", "Priority", "Status", "Date"]
    widths = [60, 140, 190, 110, 130, 120]

    table_header = ctk.CTkFrame(
        incidents_frame,
        fg_color=SECONDARY,
        corner_radius=8
    )
    table_header.pack(fill="x", padx=15, pady=(15, 5))

    for col, width in zip(columns, widths):
        label = ctk.CTkLabel(
            table_header,
            text=col,
            width=width,
            font=("Segoe UI", 13, "bold"),
            text_color=WHITE
        )
        label.pack(side="left", padx=2, pady=12)

        
    rows_frame = ctk.CTkScrollableFrame(
        incidents_frame,
        fg_color="transparent"
    )
    rows_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))


    incidents = get_all_incidents()  # Fetch all incidents from the backend

    
    
# Function to change the status of an incident that call the backend function of update_incident_status 

    def change_status(incident, new_status):
        try:
            success, message = update_incident_status(
                username,
                incident["incident_id"],
                new_status,
                "Status changed by admin"
            )

            if success:
                messagebox.showinfo("Success", message)
            else:
                messagebox.showerror("Update Failed", message)

        except Exception as error:
            print(f"Status update error: {error}")
            messagebox.showerror(
                "Error",
                "Unable to update incident status."
            )

        refresh_incidents()      # Refresh the incidents list after status change

  
    def open_comment_window(incident):
        if role != "Admin":
            messagebox.showerror(
                "Access Denied",
                "Only administrators can add comments."
            )
            return

        comment_window = ctk.CTkToplevel(win)
        comment_window.title(
            f"Add Comment - Incident #{incident['incident_id']}"
        )
        comment_window.geometry("500x400")
        comment_window.resizable(False, False)
        comment_window.configure(fg_color=BG)

        comment_window.transient(win)
        comment_window.grab_set()

        ctk.CTkLabel(
            comment_window,
            text=f"Incident #{incident['incident_id']}",
            font=("Segoe UI", 22, "bold"),
            text_color=WHITE
        ).pack(pady=(25, 10))

        ctk.CTkLabel(
            comment_window,
            text="Write a comment for this incident:",
            font=("Segoe UI", 14),
            text_color=MUTED
        ).pack(pady=(0, 15))

        comment_entry = ctk.CTkTextbox(
            comment_window,
            width=420,
            height=160,
            fg_color=CARD,
            text_color=TEXT,
            border_color=BORDER,
            border_width=1
        )
        comment_entry.pack(pady=10)

        def save_comment():
            comment_text = comment_entry.get(
                "1.0", "end-1c"
            ).strip()

            if not comment_text:
                messagebox.showwarning(
                    "Empty Comment",
                    "Please enter a comment.",
                    parent=comment_window
                )
                return

            try:
                success, message = add_incident_comment(
                    username,
                    incident["incident_id"],
                    comment_text
                )

                if success:
                    messagebox.showinfo(
                        "Success",
                        message,
                        parent=comment_window
                    )
                    comment_window.destroy()
                else:
                    messagebox.showerror(
                        "Error",
                        message,
                        parent=comment_window
                    )

            except Exception as error:
                print(f"Comment error: {error}")
                messagebox.showerror(
                    "Error",
                    "Unable to save comment.",
                    parent=comment_window
                )

        ctk.CTkButton(
            comment_window,
            text="Save Comment",
            width=200,
            height=40,
            fg_color=BUTTON,
            command=save_comment
        ).pack(pady=15)

    def display_incidents(search_text=""):
        for widget in rows_frame.winfo_children():
            widget.destroy()

        search_text = search_text.lower().strip()

        selected_status = status_filter.get()
        selected_priority = priority_filter.get()

        filtered = [                            # filtering baed on search text, status and priority from the backend incidents list
    incident for incident in incidents
    if (
        search_text in str(incident["incident_id"]).lower()
        or search_text in incident["employee"].lower()
        or search_text in incident["attack_type"].lower()
    )
    and (
        selected_status == "All Status"
        or incident["status"] == selected_status
    )
    and (
        selected_priority == "All Priorities"
        or incident["priority"] == selected_priority
    )
]

        if not filtered:
            ctk.CTkLabel(
                rows_frame,
                text="No incidents found.",
                font=("Segoe UI", 15),
                text_color=MUTED
            ).pack(pady=30)
            return

        for incident in filtered:
            row = ctk.CTkFrame(
                rows_frame,
                fg_color=CARD_HOVER,
                corner_radius=6
            )
            row.pack(fill="x", padx=5, pady=4)

            values = [                                      # values to display in the table for each incident
                incident["incident_id"],
                incident["employee"],
                incident["attack_type"],
                incident["priority"],
                incident["status"],
                incident["created_at"][:10]  # display only the date part
            ]

            for index, (value, width) in enumerate(zip(values, widths)):
                color = TEXT

                if index == 3:
                    color = PRIORITY_COLORS.get(value, TEXT)
                elif index == 4:
                    color = STATUS_COLORS.get(value, TEXT)

                label = ctk.CTkLabel(
                    row,
                    text=str(value),
                    width=width,
                    font=("Segoe UI", 12),
                    text_color=color
                )
                label.pack(side="left", padx=2, pady=10)

            status_menu = ctk.CTkOptionMenu(
                row,
                values=["Pending", "In Progress", "Resolved"],
                width=125,
                height=30,
                font=("Segoe UI", 11),
                fg_color=SECONDARY,
                button_color=PRIMARY,
                button_hover_color=PRIMARY_HOVER,
                command=lambda value, inc=incident: change_status(inc, value)
            )
            
            status_menu.set(incident["status"])
            status_menu.pack(side="left", padx=5)
            comment_button = ctk.CTkButton(
                row,
                text="Add Comment",
                width=110,
                height=30,
                font=("Segoe UI", 11),
                fg_color=PRIMARY,
                command=lambda inc=incident: open_comment_window(inc)
            )

            comment_button.pack(side="left", padx=5)
    search_entry.bind(
        "<KeyRelease>",
        lambda event: display_incidents(search_entry.get())
    )

    
    def refresh_incidents():    # Refresh the incidents list by fetching the latest data from the backend and updating the display
        nonlocal incidents      # Fetch the latest incidents from the backend fuction get_all_incidents

        incidents = get_all_incidents()    # to read the the incidents from database and update the incidents list
        display_incidents(search_entry.get())

    status_filter.configure(
        command=lambda value: display_incidents(search_entry.get())
    )

    priority_filter.configure(
        command=lambda value: display_incidents(search_entry.get())
    )

    display_incidents()
