import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

from frontend.b_mainlayout import *
from backend.o_incident_management import get_monthly_report    # function to get monthly incident data from the backend

def create_monthlyreport(win, username="user", role="Admin",
                         on_navigate=None, on_logout=None):

    win.title("CyberGuard - Monthly Report")

    content = create_layout(
        win,
        active_page="Monthly Report",
        username=username,
        role=role,
        on_navigate=on_navigate,
        on_logout=on_logout
    )

    


    title = ctk.CTkLabel(
        content ,
        text="Monthly Security Report",
        font=("Segoe UI", 28, "bold"),
        text_color=WHITE
    )
    title.pack(anchor="w", pady=(10, 5))

    subtitle = ctk.CTkLabel(
        content,
        text="Security incident statistics and analysis.",
        font=("Segoe UI", 14),
        text_color=MUTED
    )
    subtitle.pack(anchor="w", pady=(0, 25))

    
    filter_frame = ctk.CTkFrame(content, fg_color="transparent")
    filter_frame.pack(fill="x", pady=(0, 20))

    month_filter = ctk.CTkOptionMenu(
        filter_frame,
        values=[
            "January", "February", "March", "April",
            "May", "June", "July", "August",
            "September", "October", "November", "December"
        ],
        width=180,
        fg_color=SECONDARY,
        button_color=PRIMARY,
        button_hover_color=PRIMARY_HOVER
    )
    month_filter.pack(side="left", padx=(0, 15))

    year_filter = ctk.CTkOptionMenu(
        filter_frame,
        values=["2025", "2026", "2027"],
        width=120,
        fg_color=SECONDARY,
        button_color=PRIMARY,
        button_hover_color=PRIMARY_HOVER
    )
    year_filter.pack(side="left")

    month_filter.set(datetime.now().strftime("%B"))
    year_filter.set(str(datetime.now().year))


# Function to load the monthly report data from the backend

    def load_monthly_report():
        selected_month = datetime.strptime(
            month_filter.get(), "%B"
        ).month

        selected_year = int(year_filter.get())

        report, error = get_monthly_report(
            selected_year,
            selected_month
        )

        if error:
            raise ValueError(error)

        return report

    stats_frame = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )
    stats_frame.pack(fill="x")

   
    cards = {}

    stats = [
        ("Total Incidents", PRIMARY),
        ("Pending", WARNING),
        ("In Progress", BUTTON),
        ("Resolved", SUCCESS)
    ]

    for label, color in stats:
        card = ctk.CTkFrame(
            stats_frame,
            fg_color=CARD,
            corner_radius=12
        )
        card.pack(side="left", fill="x", expand=True, padx=6)

        ctk.CTkLabel(
            card,
            text=label,
            font=("Segoe UI", 14),
            text_color=MUTED
        ).pack(pady=(20, 8))

        value_label = ctk.CTkLabel(
            card,
            text="0",
            font=("Segoe UI", 32, "bold"),
            text_color=color
        )
        value_label.pack(pady=(0, 20))

        cards[label] = value_label

# Function to update the statistics cards based on the monthly report data on the frontend
        def update_statistics(report):
         totals = report["totals"]

         cards["Total Incidents"].configure(
            text=str(totals["total"])
        )

         cards["Pending"].configure(
            text=str(totals["pending"])
        )

         cards["In Progress"].configure(
            text=str(totals["in_progress"])
        )

         cards["Resolved"].configure(
            text=str(totals["resolved"])
        )


    
    
    analysis_frame = ctk.CTkFrame(
        content,
        fg_color=CARD,
        corner_radius=12
    )
    analysis_frame.pack(fill="both", expand=True, pady=(25, 0))

    ctk.CTkLabel(
        analysis_frame,
        text="Attack Type Analysis",
        font=("Segoe UI", 20, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=20, pady=(15, 10))

    analysis_results = ctk.CTkScrollableFrame(
        analysis_frame,
        fg_color="transparent"
    )
    analysis_results.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=(0, 15)
    )

    def update_attack_analysis(report):
        for widget in analysis_results.winfo_children():
            widget.destroy()

        attack_counts = report["by_attack"]

        if not attack_counts:
            ctk.CTkLabel(
                analysis_results,
                text="No incidents recorded for this month.",
                font=("Segoe UI", 14),
                text_color=MUTED
            ).pack(pady=20)
            return

        for attack in attack_counts:
            attack_type = attack["attack_type"]
            count = attack["total"]

            row = ctk.CTkFrame(
                analysis_results,
                fg_color=CARD_HOVER,
                corner_radius=8
            )
            row.pack(fill="x", pady=5)

            ctk.CTkLabel(
                row,
                text=attack_type,
                font=("Segoe UI", 14),
                text_color=WHITE
            ).pack(side="left", padx=15, pady=12)

            ctk.CTkLabel(
                row,
                text=f"{count} incident(s)",
                font=("Segoe UI", 14, "bold"),
                text_color=SUCCESS
            ).pack(side="right", padx=15)

    
    
    recommendations_frame = ctk.CTkFrame(
        content,
        fg_color=CARD,
        corner_radius=12
    )
    recommendations_frame.pack(fill="x", pady=(15, 0))

    ctk.CTkLabel(
        recommendations_frame,
        text="DSS Recommendations",
        font=("Segoe UI", 20, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=20, pady=(15, 10))

    recommendations_results = ctk.CTkFrame(
        recommendations_frame,
        fg_color="transparent"
    )
    recommendations_results.pack(fill="x", padx=20, pady=(0, 15))
    
# function to generate recommendations based on the monthly report data

    def update_recommendations(report):
        for widget in recommendations_results.winfo_children():
            widget.destroy()

        totals = report["totals"]
        attack_counts = report["by_attack"]

        recommendations = []

        high_priority = totals.get("high_unresolved", 0)
        pending = totals["pending"]

        if high_priority:
            recommendations.append(
                f"Review {high_priority} unresolved high-priority incident(s) immediately."
            )

        if pending:
            recommendations.append(
                f"Follow up on {pending} pending incident(s)."
            )

        for attack in attack_counts:
            attack_type = attack["attack_type"]
            count = attack["total"]

            if count >= 2:
                recommendations.append(
                    f"Investigate recurring {attack_type} incidents ({count} reports)."
                )

        if not recommendations:
            recommendations.append(
                "No immediate action identified from the available incident data."
            )

        for recommendation in recommendations:
            ctk.CTkLabel(
                recommendations_results,
                text="• " + recommendation,
                font=("Segoe UI", 13),
                text_color=TEXT,
                anchor="w",
                justify="left",
                wraplength=750
            ).pack(fill="x", pady=5)

    


# Refresh report data when month or year selection changes
    def refresh_report():
        try:
            report = load_monthly_report()

            print("MONTHLY REPORT DATA:", report)

            update_statistics(report)
            update_attack_analysis(report)
            update_recommendations(report)

        except Exception as error:
            print(f"Monthly report error: {error}")

            messagebox.showerror(
                "Report Error",
                "Unable to load monthly security report."
            )

    month_filter.configure(
        command=lambda value: refresh_report()
    )

    year_filter.configure(
        command=lambda value: refresh_report()
    )

    refresh_report()