from backend.o_incident_management import (
    get_my_incidents,
    get_incident_comments
)
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from frontend.b_mainlayout import *

def create_my_reports(win,username="user",role="role",on_navigate=None, on_logout=None):
    win.title("Employee Reports")
    content=create_layout(win,username=username,role=role,active_page="My Reports",on_navigate=on_navigate,on_logout=on_logout)
    #Title:
    title_frame=ctk.CTkFrame(content,fg_color="transparent")
    title_frame.pack(anchor="w",pady=(5,0))
    blueline=ctk.CTkFrame(title_frame,width=7,height=30,fg_color="blue",corner_radius=3)
    blueline.pack(side="left",anchor="w",padx=(0,5))
    tabname=ctk.CTkLabel(title_frame,text="My Reports",text_color=WHITE,font=("Arial",30,"bold"))
    tabname.pack(anchor="w",pady=(0))
    subname=ctk.CTkLabel(content,text="View And Track All Your Submitted Reports",text_color=MUTED,font=("Segoe UI",16))
    subname.pack(anchor="w",padx=10,pady=(5,20))
    #Search frame:
    search_frame=ctk.CTkFrame(content,fg_color="transparent")
    search_frame.pack(fill="x",padx=10,pady=20)
    search_entry=ctk.CTkEntry(search_frame,width=550,height=40,placeholder_text="Search by ID or incident type...",fg_color=CARD,text_color=WHITE,border_color=TEXT,border_width=1,font=("Segoe UI",15))
    search_entry.pack(anchor="w")
    status=ctk.CTkComboBox(search_frame,values=["All","Pending","In Progress","Resolved"],width=200,height=40,font=("Segoe UI",13),fg_color=CARD,border_color=TEXT,border_width=1,button_color=TEXT,button_hover_color=PRIMARY_HOVER,dropdown_fg_color=CARD,dropdown_text_color=WHITE)
    status.set("All")
    status.place(relx=0.7,rely=0.0)
    #Table:
    table_frame=ctk.CTkFrame(content,fg_color="transparent",corner_radius=10,border_color=BORDER,border_width=2)
    table_frame.pack(fill="both",expand=True,padx=5,pady=5)
    table_headers = [
    "ID", "Type", "Priority", "Status", "Date", "Comments"
]
    header_frame=ctk.CTkFrame(table_frame,fg_color=HEADER,corner_radius=10)
    header_frame.pack(fill="x",padx=5,pady=5)
    column_weights = [2, 3, 2, 2, 2, 2]
    for column_index,heading in enumerate(table_headers):
        header_frame.grid_columnconfigure(column_index,weight=column_weights[column_index],uniform="table_columns")
        ctk.CTkLabel(header_frame,text=heading,text_color=WHITE,font=("Segoe UI",15,"bold"),anchor="w").grid(row=0,column=column_index)


        # to get the reports from the backend

    reports = get_my_incidents(username)

    def open_comments_window(incident_id):
        comments_window = ctk.CTkToplevel(win)
        comments_window.title(f"Comments - Incident #{incident_id}")
        comments_window.geometry("550x450")
        comments_window.resizable(False, False)
        comments_window.configure(fg_color=BG)

        comments_window.transient(win)

        ctk.CTkLabel(
            comments_window,
            text=f"Incident #{incident_id} - Admin Comments",
            font=("Segoe UI", 21, "bold"),
            text_color=WHITE
        ).pack(pady=(20, 15))

        comments_frame = ctk.CTkScrollableFrame(
            comments_window,
            fg_color=CARD,
            corner_radius=10
        )
        comments_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15)
        )

        try:
            comments, error = get_incident_comments(
                username,
                incident_id
            )
        except Exception as exc:
            print(f"Comments loading error: {exc}")
            comments, error = [], "Unable to load comments."

        if error:
            messagebox.showerror(
                "Error",
                error,
                parent=comments_window
            )
            comments_window.destroy()
            return

        if not comments:
            ctk.CTkLabel(
                comments_frame,
                text="No admin comments yet.",
                font=("Segoe UI", 14),
                text_color=MUTED
            ).pack(pady=35)

        for comment in comments:
            comment_card = ctk.CTkFrame(
                comments_frame,
                fg_color=CARD_HOVER,
                corner_radius=8
            )
            comment_card.pack(
                fill="x",
                padx=10,
                pady=8
            )

            ctk.CTkLabel(
                comment_card,
                text=f"Admin: {comment['admin']}",
                font=("Segoe UI", 13, "bold"),
                text_color=WHITE
            ).pack(anchor="w", padx=12, pady=(10, 3))

            ctk.CTkLabel(
                comment_card,
                text=comment["created_at"],
                font=("Segoe UI", 11),
                text_color=MUTED
            ).pack(anchor="w", padx=12)

            ctk.CTkLabel(
                comment_card,
                text=comment["comment_text"],
                font=("Segoe UI", 14),
                text_color=TEXT,
                wraplength=460,
                justify="left",
                anchor="w"
            ).pack(fill="x", padx=12, pady=(8, 12))

        ctk.CTkButton(
            comments_window,
            text="Close",
            width=150,
            height=35,
            fg_color=BUTTON,
            command=comments_window.destroy
        ).pack(pady=(0, 15))

    def display_reports():
        for widget in table_frame.winfo_children()[1:]:
            widget.destroy()

        search_text = search_entry.get().strip().lower()
        selected_status = status.get()
        matching_reports = 0
        row_container=ctk.CTkScrollableFrame(table_frame,fg_color="transparent")
        row_container.pack(fill="both",expand=True,padx=10,pady=2)

        # to display the reports in the table
        for report in reports:
         report_id = f"#{report['incident_id']}"
         incident_type = report["attack_type"]
         report_status = report["status"]


         matches_search = (
            search_text in report_id.lower()
            or search_text in incident_type.lower()
        )

         matches_status = (
            selected_status == "All"
            or selected_status == report_status
        )

         if not (matches_search and matches_status):
             continue

         matching_reports += 1

         row_frame=ctk.CTkFrame(row_container,fg_color=CARD,corner_radius=10)
         row_frame.pack(fill="x",expand=True,padx=5,pady=5)


 # to display the report values in the table
         row_values = [
    f"#{report['incident_id']}",
    report["attack_type"],
    report["priority"],
    report["status"],
    report["created_at"][:10]   # to display only the date part of the time
]

         for i, value in enumerate(row_values):

                row_frame.grid_columnconfigure(i,weight=column_weights[i],uniform="table_columns")
                if i==2:
                    ctk.CTkLabel(row_frame,text=value,text_color=WHITE,font=("Segoe UI",20,),fg_color=PRIORITY_COLORS[value],width=40,height=21,corner_radius=10,anchor="w").grid(row=0,column=i,padx=5,pady=5)
                elif i==3:
                    ctk.CTkLabel(row_frame,text=value,text_color=WHITE,font=("Segoe UI",20,),fg_color=STATUS_COLORS[value],width=40,height=21,corner_radius=10,anchor="w").grid(row=0,column=i,padx=5,pady=5)
                else:
                    ctk.CTkLabel(row_frame,text=value,text_color=WHITE,font=("Segoe UI",20,),anchor="w").grid(row=0,column=i,padx=5)

    # to display a message if no reports match the search
         row_frame.grid_columnconfigure(
             5,
             weight=column_weights[5],
             uniform="table_columns"
         )

         comments_button = ctk.CTkButton(
             row_frame,
             text="View Comments",
             width=110,
             height=30,
             font=("Segoe UI", 12),
             fg_color=PRIMARY,
             command=lambda iid=report["incident_id"]: open_comments_window(iid)
         )

         comments_button.grid(
             row=0,
             column=5,
             padx=5,
             pady=5
         )
         if matching_reports == 0:
          ctk.CTkLabel(
        row_container,     # to display the message in the a frame that contains the rows of the table
        text="No reports found.",
        text_color=MUTED,
        font=("Segoe UI", 16)
    ).pack(pady=30)

    search_entry.bind("<KeyRelease>",lambda event: display_reports())
    status.configure(command=lambda selected: display_reports())
    display_reports()


#Main Window:
if __name__ == "__main__":
    app = ctk.CTk()
    create_my_reports(app)
    app.mainloop()
