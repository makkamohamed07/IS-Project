import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from b_mainlayout import *

def create_my_reports(win, on_navigate=None, on_logout=None):
    win.title("Employee Reports")
    content=create_layout(win,active_page="My Reports",on_navigate=on_navigate,on_logout=on_logout)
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
    table_headers=["ID","Type","Priority","Status","Date"]
    header_frame=ctk.CTkFrame(table_frame,fg_color=HEADER,corner_radius=10)
    header_frame.pack(fill="x",padx=5,pady=5)
    column_weights=[2,3,2,2,2]
    for column_index,heading in enumerate(table_headers):
        header_frame.grid_columnconfigure(column_index,weight=column_weights[column_index],uniform="table_columns")
        ctk.CTkLabel(header_frame,text=heading,text_color=WHITE,font=("Segoe UI",15,"bold"),anchor="w").grid(row=0,column=column_index)
 
    reports = [
    ("#101","Phishing","High","Pending","2026-11-20"),
    ("#103","Phishing","Low","Resolved","2026-11-05"),
    ("#104","Unauthorized Access","Medium","Resolved","2026-10-28")]
    
    def display_reports():
        for widget in table_frame.winfo_children()[1:]:
            widget.destroy()

        search_text = search_entry.get().strip().lower()
        selected_status = status.get()

        for report in reports:
            report_id = report[0].lower()
            incident_type = report[1].lower()
            report_status = report[3]
            matching_reports = 0

            matches_search = (
                search_text in report_id
                or search_text in incident_type
            )

            matches_status = (
                selected_status == "All"
                or selected_status == report_status
            )

            if not (matches_search and matches_status):
                continue
            matching_reports += 1

            row_frame = ctk.CTkFrame(
                table_frame,
                fg_color=CARD,
                corner_radius=10
            )
            row_frame.pack(fill="both", expand=True, padx=5, pady=5)

            for column_index, value in enumerate(report):
                row_frame.grid_columnconfigure(
                    column_index,
                    weight=column_weights[column_index],
                    uniform="table_columns"
                )

                if column_index == 2:
                    ctk.CTkLabel(
                        row_frame,
                        text=value,
                        text_color=WHITE,
                        font=("Segoe UI", 15),
                        fg_color=PRIORITY_COLORS[value],
                        width=40,
                        height=21,
                        corner_radius=10,
                        anchor="w"
                    ).grid(row=0, column=column_index, padx=5, pady=5)

                elif column_index == 3:
                    ctk.CTkLabel(
                        row_frame,
                        text=value,
                        text_color=WHITE,
                        font=("Segoe UI", 15),
                        fg_color=STATUS_COLORS.get(value, PRIMARY),
                        width=40,
                        height=21,
                        corner_radius=10,
                        anchor="w"
                    ).grid(row=0, column=column_index, padx=5, pady=5)

                else:
                    ctk.CTkLabel(
                        row_frame,
                        text=value,
                        text_color=WHITE,
                        font=("Segoe UI", 15),
                        anchor="w"
                    ).grid(row=0, column=column_index, padx=5)

        if matching_reports == 0:
            ctk.CTkLabel(
                table_frame,
                text="No reports found.",
                text_color=MUTED,
                font=("Segoe UI", 16)
            ).pack(pady=30)                
    search_entry.bind(
        "<KeyRelease>",
        lambda event: display_reports()
    )

    status.configure(
        command=lambda selected: display_reports()
    )

    display_reports()
    

#Main Window:
if __name__ == "__main__":
    app = ctk.CTk()
    create_my_reports(app)
    app.mainloop()