
import customtkinter as ctk
from b_mainlayout import *

incidents = [
    {
        "id": 1,
        "employee": "Mohamed",
        "attack_type": "Phishing",
        "priority": "High",
        "status": "Pending",
        "date": "2026-12-01"
    },
    {
        "id": 2,
        "employee": "Ahmed",
        "attack_type": "Malware",
        "priority": "High",
        "status": "In Progress",
        "date": "2026-12-02"
    },
    {
        "id": 3,
        "employee": "Sara",
        "attack_type": "Unauthorized Access",
        "priority": "Medium",
        "status": "Resolved",
        "date": "2026-12-03"
    },
    {
        "id": 4,
        "employee": "Omar",
        "attack_type": "Social Engineering",
        "priority": "Low",
        "status": "Pending",
        "date": "2026-12-04"
    }
]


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

    
    def change_status(incident, new_status):
        incident["status"] = new_status
        display_incidents(search_entry.get())

    def display_incidents(search_text=""):
        for widget in rows_frame.winfo_children():
            widget.destroy()

        search_text = search_text.lower().strip()

        selected_status = status_filter.get()
        selected_priority = priority_filter.get()

        filtered = [
            incident for incident in incidents
            if (
                search_text in str(incident["id"]).lower()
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

            values = [
                incident["id"],
                incident["employee"],
                incident["attack_type"],
                incident["priority"],
                incident["status"],
                incident["date"]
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

    search_entry.bind(
        "<KeyRelease>",
        lambda event: display_incidents(search_entry.get())
    )

    status_filter.configure(
        command=lambda value: display_incidents(search_entry.get())
    )

    priority_filter.configure(
        command=lambda value: display_incidents(search_entry.get())
    )

    display_incidents()
