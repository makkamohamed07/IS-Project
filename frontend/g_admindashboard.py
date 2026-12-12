from backend.o_incident_management import get_all_incidents
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from frontend.b_mainlayout import *

def create_admindashboard(win,username="user",role="Admin",on_navigate=None, on_logout=None):
    win.title("Admin Dashboard")
    content=create_layout(win,active_page="Dashboard",role=role,username=username,on_navigate=on_navigate,on_logout=on_logout)
    #Title frame:
    Title_frame=ctk.CTkFrame(content,fg_color="transparent")
    Title_frame.pack(anchor="w",pady=(5,0))
    #blue line:
    blueline=ctk.CTkFrame(Title_frame,width=7,height=30,fg_color="blue",corner_radius=3)
    blueline.pack(side="left",anchor="w",padx=(0,5))
    #Welcome Message:
    tabname=ctk.CTkLabel(Title_frame,text="Admin Dashboard",font=("Arial",30,"bold"),text_color=WHITE)
    tabname.pack(anchor="w",pady=(0))
    #submessage:
    welcom=ctk.CTkLabel(content,text=f"Welcome {username}",font=("Segoe UI",16),text_color=MUTED)
    welcom.pack(anchor="w",padx=10,pady=(5,20))

    reports = get_all_incidents()    #Cards:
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

        in_progress_count = sum(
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
            in_progress_count,
            resolved_count
        )
    
    total,high_count,pending_count,in_progress_count,resolved_count=get_dashboard_data(reports)

    cards_frame=ctk.CTkFrame(content,fg_color="transparent")
    cards_frame.pack(fill="x",pady=10)
    TotalIncidents=ctk.CTkImage(dark_image=Image.open(assetspath("total-incidents-icon-outline.png")),size=(35,35))
    Highpriority=ctk.CTkImage(dark_image=Image.open(assetspath("high-priority-icon.png")),size=(35,35))
    pending=ctk.CTkImage(dark_image=Image.open(assetspath("pending.png")),size=(35,35))
    Resolved=ctk.CTkImage(dark_image=Image.open(assetspath("resolved.png")),size=(35,35)) 
    cards = [("Total Incidents",str(total),WHITE,TotalIncidents),("High Priority",str(high_count),WHITE,Highpriority),("Pending",str(pending_count),WHITE,pending),("Resolved",str(resolved_count),WHITE,Resolved)]
    for name,number,color,icon in cards:
        card=ctk.CTkFrame(cards_frame,fg_color=CARD,corner_radius=10,border_color=BORDER,border_width=2)
        card.pack(side="left",fill="both",padx=10,expand=True)
        ctk.CTkLabel(card,text=name,text_color=TEXT,font=("Segoe UI",20)).pack(anchor="w",padx=10,pady=(5,5))
        row=ctk.CTkFrame(card,fg_color="transparent")
        row.pack(anchor="sw",padx=10,pady=(5,10))
        ctk.CTkLabel(row,text="",image=icon).pack(side="left",padx=10)
        ctk.CTkLabel(row,text=number,text_color=color,font=("Segoe UI",20,"bold")).pack(padx=10,side="right")
    
    bottom_frame=ctk.CTkFrame(content,fg_color="transparent")
    bottom_frame.pack(fill="both",expand=True,padx=5,pady=5)
    #Recent Incidents:
    incidents=ctk.CTkFrame(bottom_frame,fg_color="transparent")
    incidents.pack(side="left",fill="both",expand=True,padx=(0,10))
    table_name=ctk.CTkLabel(incidents,text="All Incidents",font=("Segoe UI",20,"bold"),text_color=WHITE)
    table_name.pack(anchor="w",padx=5,pady=5)
    recentIncidents_table=ctk.CTkFrame(incidents,fg_color="transparent",border_color=BORDER,border_width=2,corner_radius=10)
    recentIncidents_table.pack(fill="both",expand=True,padx=5,pady=5)
   
    recentHeaders=["ID","Type","Priority","Status","Reported By","Date"]
    weights=[2,4,2,3,3,4]
    table_header=ctk.CTkFrame(recentIncidents_table,fg_color=HEADER,corner_radius=10)
    table_header.pack(fill="x",padx=5,pady=5)
    for i , heading in enumerate(recentHeaders):
        table_header.grid_columnconfigure(i,weight=weights[i],uniform="table_columns")
        ctk.CTkLabel(table_header,text=heading,text_color=WHITE,font=("Segoe UI",15,"bold"),anchor="w").grid(row=0,column=i)
    rows_container=ctk.CTkScrollableFrame(recentIncidents_table,fg_color="transparent")
    rows_container.pack(fill="both",expand=True,padx=2,pady=2)
    recent_reports = sorted(
        reports,
        key=lambda report: (
            report["created_at"],
            report["incident_id"]
        ),
        reverse=True
    )

    if not recent_reports:
        ctk.CTkLabel(
            rows_container,
            text="No incidents reported yet.",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).pack(pady=30)

    for report in recent_reports:
        row_frame = ctk.CTkFrame(
            rows_container,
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
            report["employee"],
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
                    text=str(value),
                    text_color=WHITE,
                    font=("Segoe UI", 17),
                    fg_color=PRIORITY_COLORS.get(value, CARD),
                    width=40,
                    height=20,
                    corner_radius=10,
                    anchor="w"
                ).grid(row=0, column=i, padx=5, pady=5)

            elif i == 3:
                ctk.CTkLabel(
                    row_frame,
                    text=str(value),
                    text_color=WHITE,
                    font=("Segoe UI", 17),
                    fg_color=STATUS_COLORS.get(value, CARD),
                    width=40,
                    height=20,
                    corner_radius=10,
                    anchor="w"
                ).grid(row=0, column=i, padx=5, pady=5)

            else:
                ctk.CTkLabel(
                    row_frame,
                    text=str(value),
                    text_color=WHITE,
                    font=("Segoe UI", 17),
                    corner_radius=10,
                    anchor="w"
                ).grid(row=0, column=i, padx=5, pady=5)
    #Recommendations:
    bulb_icon=ctk.CTkImage(dark_image=Image.open(assetspath("idea_bulb.png")),light_image=Image.open(assetspath("idea_bulb.png")),size=(30,30))
    lock_icon=ctk.CTkImage(dark_image=Image.open(assetspath("lock.png")),light_image=Image.open(assetspath("lock.png")),size=(30,30))
    shield_icon=ctk.CTkImage(dark_image=Image.open(assetspath("shield_alert.png")),light_image=Image.open(assetspath("shield_alert.png")),size=(30,30))
    recommendations=ctk.CTkFrame(bottom_frame,fg_color="transparent",width=320,height=250,corner_radius=10,border_color=BORDER,border_width=2)
    recommendations.pack(side="right",anchor="w",expand=False,pady=(40,5))
    recommendations.pack_propagate(False)
    incidents.pack_propagate(False)
    side_title_frame=ctk.CTkFrame(recommendations,fg_color="transparent")
    side_title_frame.pack(anchor="w",fill="x",padx=5,pady=5)
    blueline=ctk.CTkFrame(side_title_frame,width=7,height=30,fg_color="blue",corner_radius=3)
    blueline.pack(side="left",anchor="w",padx=(10,0),pady=10)
    recommendation_lable=ctk.CTkLabel(side_title_frame,text="DSS Recommendations",text_color=WHITE,font=("Segoe UI",18,"bold"))
    recommendation_lable.pack(anchor="w",padx=(5),pady=10)
   
    def get_recommendations(reports):
        recommendations_data = []

        high_unresolved = sum(
            1 for report in reports
            if report["priority"] == "High"
            and report["status"] != "Resolved"
        )

        pending_count = sum(
            1 for report in reports
            if report["status"] == "Pending"
        )

        in_progress_count = sum(
            1 for report in reports
            if report["status"] == "In Progress"
        )

        if high_unresolved > 0:
            recommendations_data.append((
                bulb_icon,
                f"Prioritize {high_unresolved} unresolved high-priority incidents."
            ))

        if pending_count > 0:
            recommendations_data.append((
                shield_icon,
                f"Investigate {pending_count} pending incidents."
            ))

        if in_progress_count > 0:
            recommendations_data.append((
                lock_icon,
                f"Follow up on {in_progress_count} incidents in progress."
            ))

        if not recommendations_data:
            recommendations_data.append((
                shield_icon,
                "No unresolved incidents require immediate action."
            ))

        return recommendations_data[:3]
    recommendations_data = get_recommendations(reports)
    for icon,recommendation in recommendations_data:
        recommendation_row=ctk.CTkFrame(recommendations,fg_color="transparent")
        recommendation_row.pack(fill="x",padx=10,pady=10)
        ctk.CTkLabel(recommendation_row,image=icon,text="").pack(side="left",padx=(0,10))
        ctk.CTkLabel(recommendation_row,text=recommendation,text_color=WHITE,font=("Segoe UI",16),anchor="w",justify="left").pack(side="left",fill="x",expand=True)
        


    
#Main Window:
if __name__=="__main__":
    app = ctk.CTk()
    create_admindashboard(app)
    app.mainloop()