from backend.o_incident_management import get_my_incidents
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from frontend.b_mainlayout import *


def create_dashboard(win,username="user",role="role",on_navigate=None, on_logout=None):
    
    win.title("Employee Dashboard")
    content = create_layout(win,active_page="Dashboard",on_navigate=on_navigate,on_logout=on_logout,username=username,role=role)

    #Title frame:
    Title_frame=ctk.CTkFrame(content,fg_color="transparent")
    Title_frame.pack(anchor="w",pady=(5,0))
    #blue line:
    blueline=ctk.CTkFrame(Title_frame,width=7,height=30,fg_color="blue",corner_radius=3)
    blueline.pack(side="left",anchor="w",padx=(0,5))
    #Welcome Message:
    tabname=ctk.CTkLabel(Title_frame,text="Employee Dashboard",font=("Arial",30,"bold"),text_color=WHITE)
    tabname.pack(anchor="w",pady=(0))
    #submessage:
    welcom=ctk.CTkLabel(content,text=f"Welcom {username}",font=("Segoe UI",16),text_color=MUTED)
    welcom.pack(anchor="w",padx=10,pady=(5,20))
    reports = get_my_incidents(username)

    #Cards:
    def get_dashboard_data(reports):
        total = len(reports)

        high_count = sum(
            1 for report in reports
            if report["priority"] == "High"
        )

        pending_count = sum(
            1 for report in reports
            if report["status"] == "Pending"
        )

        inProgress_count = sum(
            1 for report in reports
            if report["status"] == "In Progress"
        )

        resolved_count = sum(
            1 for report in reports
            if report["status"] == "Resolved"
        )

        return (
            total,
            high_count,
            pending_count,
            inProgress_count,
            resolved_count
        )
    
    total,high_count,pending_count,inProgress_count,resolved_count=get_dashboard_data(reports)

    cards_frame=ctk.CTkFrame(content,fg_color="transparent")
    cards_frame.pack(fill="x",pady=10)
    pending=ctk.CTkImage(dark_image=Image.open(assetspath("pending.png")),size=(35,35))
    inprog=ctk.CTkImage(dark_image=Image.open(assetspath("in_progress.png")),size=(35,35))
    resolved=ctk.CTkImage(dark_image=Image.open(assetspath("resolved.png")),size=(35,35))
    cards=[("My Reports",str(total),WHITE,None),("Pending",str(pending_count),WHITE,pending),("In Progress",str(inProgress_count),WHITE,inprog),("Resolved",str(resolved_count),WHITE,resolved)]
    for text,number,color,image in cards:
        card=ctk.CTkFrame(cards_frame,fg_color=CARD,corner_radius=10,border_width=2,border_color=BORDER)
        card.pack(side="left",fill="both",expand=True,padx=10)
        ctk.CTkLabel(card,text=text,font=("Segoe UI",20),text_color=TEXT).pack(anchor="w",padx=10,pady=(5,5))
        row=ctk.CTkFrame(card,fg_color="transparent")
        row.pack(anchor="sw",padx=10,pady=(5,10))
        if image:
            ctk.CTkLabel(row,text="",image=image).pack(side="left",padx=10)
        ctk.CTkLabel(row,text=number,font=("Segoe UI",20,"bold"),text_color=color).pack(side="right")

    #report button:
    
    report_button = ctk.CTkButton(
        content,
        fg_color=BUTTON,
        height=50,
        text="+ Report New Incident",
        font=("Segoe UI", 15, "bold"),
        text_color=WHITE,corner_radius=10,border_color=TEXT,border_width=1,hover_color=PRIMARY,
        command=lambda: on_navigate("New Incident") if on_navigate else None)

    report_button.pack(fill="x",padx=5,pady=10)

    #Incidents Table:
    recent=ctk.CTkLabel(content,text="Recent Reports",text_color=WHITE,font=("Segoe UI",18,"bold"))
    recent.pack(anchor="w",padx=5,pady=5)
    table_frame=ctk.CTkFrame(content,fg_color="transparent",corner_radius=10,border_color=BORDER,border_width=2)
    table_frame.pack(fill="both",expand=True,padx=5,pady=5)
    Theaders=["ID","Type","Priority","Status","Date"]
    header_frame=ctk.CTkFrame(table_frame,fg_color=HEADER,corner_radius=10)
    header_frame.pack(fill="x",padx=5,pady=5)
    weights=[2,3,2,2,2]
    for i,heading in enumerate(Theaders):
        header_frame.grid_columnconfigure(i,weight=weights[i],uniform="table_columns")
        ctk.CTkLabel(header_frame,text=heading,text_color=WHITE,font=("Segoe UI",15,"bold"),anchor="w").grid(row=0,column=i)
 
    rows_frame = ctk.CTkScrollableFrame(
        table_frame,
        fg_color="transparent"
    )
    rows_frame.pack(fill="both", expand=True, padx=5, pady=5)

    recent_reports = reports
    
    if not recent_reports:
        ctk.CTkLabel(
            table_frame,
            text="No incidents reported yet.",
            text_color=MUTED,
            font=("Segoe UI", 15)
        ).pack(pady=30)

    for report in recent_reports:
        row_frame = ctk.CTkFrame(
            rows_frame,
            fg_color=CARD,
            corner_radius=10
        )
        row_frame.pack(
            fill="x",
            expand=True,
            padx=5,
            pady=5
        )

        row_values = [
            f"#{report['incident_id']}",
            report["attack_type"],
            report["priority"],
            report["status"],
            report["created_at"][:10]
        ]

        for i, value in enumerate(row_values):
            row_frame.grid_columnconfigure(
                i,
                weight=weights[i],
                uniform="table_columns"
            )

            if i == 2:
                ctk.CTkLabel(
                    row_frame,
                    text=value,
                    text_color=WHITE,
                    font=("Segoe UI", 20),
                    fg_color=PRIORITY_COLORS.get(value, CARD),
                    width=40,
                    height=20,
                    corner_radius=10,
                    anchor="w"
                ).grid(row=0, column=i, padx=5, pady=5)

            elif i == 3:
                ctk.CTkLabel(
                    row_frame,
                    text=value,
                    text_color=WHITE,
                    font=("Segoe UI", 20),
                    fg_color=STATUS_COLORS.get(value, CARD),
                    width=40,
                    height=20,
                    corner_radius=10,
                    anchor="w"
                ).grid(row=0, column=i, padx=5, pady=5)

            else:
                ctk.CTkLabel(
                    row_frame,
                    text=value,
                    text_color=WHITE,
                    font=("Segoe UI", 20),
                    anchor="w"
                ).grid(row=0, column=i, padx=5, pady=5)
    
# Main Window

if __name__ == "__main__":
    app = ctk.CTk()
    create_dashboard(app)
    app.mainloop()
