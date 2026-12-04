import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from b_mainlayout import *

def create_admindashboard(win,username="Admin1",role="Admin"):
    win.title("Admin Dashboard")
    content=create_layout(win,active_page="Dashboard",role=role,username=username)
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

    #Cards:
    cards_frame=ctk.CTkFrame(content,fg_color="transparent")
    cards_frame.pack(fill="x",pady=10)
    TotalIncidents=ctk.CTkImage(dark_image=Image.open(assetspath("total-incidents-icon-outline.png")),size=(35,35))
    Highpriority=ctk.CTkImage(dark_image=Image.open(assetspath("high-priority-icon.png")),size=(35,35))
    pending=ctk.CTkImage(dark_image=Image.open(assetspath("pending.png")),size=(35,35))
    Resolved=ctk.CTkImage(dark_image=Image.open(assetspath("resolved.png")),size=(35,35)) 
    cards = [("Total Incidents","24",WHITE,TotalIncidents),("High Priority","5",WHITE,Highpriority),("Pending","8",WHITE,pending),("Resolved","11",WHITE,Resolved)]
    for name,number,color,icon in cards:
        card=ctk.CTkFrame(cards_frame,fg_color=CARD,corner_radius=10,border_color=BORDER,border_width=2)
        card.pack(side="left",fill="both",padx=10,expand=True)
        ctk.CTkLabel(card,text=name,text_color=TEXT,font=("Segoe UI",20)).pack(anchor="w",padx=10,pady=(5,5))
        row=ctk.CTkFrame(card,fg_color="transparent")
        row.pack(anchor="sw",padx=10,pady=(5,10))
        ctk.CTkLabel(row,text="",image=icon).pack(side="left",padx=10)
        ctk.CTkLabel(row,text=number,text_color=color,font=("Segoe UI",20,"bold")).pack(padx=10,side="right")

    #Recent Incidents:
    blueline=ctk.CTkFrame(content,width=7,height=30,fg_color="blue",corner_radius=3)
    blueline.pack(side="left",anchor="nw",padx=(10,5),pady=(10,5))
    #Welcome Message:
    table_name=ctk.CTkLabel(content,text="Recent Incidents",font=("Segoe UI",25),text_color=WHITE)
    table_name.pack(side="left",anchor="nw",pady=(5,5))
    recentIncidents_frame=ctk.CTkFrame(content,fg_color="transparent",border_color=BORDER,border_width=2,corner_radius=10)
    recentIncidents_frame.pack(fill="x",padx=10)
   
    recentHeaders=["ID","Type","Priority","Status","Reported By","Date"]
    weights=[1,3,2,2,3,4]
    table_header=ctk.CTkFrame(recentIncidents_frame,fg_color=HEADER,corner_radius=10)
    table_header.pack(fill="x",padx=5,pady=5)
    

    
#Main Window:
if __name__=="__main__":
    app = ctk.CTk()
    create_admindashboard(app)
    app.mainloop()