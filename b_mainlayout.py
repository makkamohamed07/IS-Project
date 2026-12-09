import tkinter as tk
import customtkinter as ctk
from PIL import Image,ImageTk,ImageOps
import os
#Theme:
BG = "#07182F"
HEADER = "#0D1E35"
CARD = "#132030"
CARD_HOVER = "#193858"
PRIMARY = "#365C91"
PRIMARY_HOVER = "#4777B5"
SECONDARY = "#192E50"
SECONDARY_HOVER = "#29466D"
WHITE = "#FFFFFF"
TEXT = "#C5D5EA"
MUTED = "#9BAFC8"
LABEL = "#AFC3DC"
SUBTLE = "#849DBB"
BORDER = "#2869A5"
SUCCESS = "#54C99A"
WARNING = "#E8B75A"
BUTTON = "#0A55C0"
# Priority Colors:
PRIORITY_COLORS = {"High": "#C83D4B","Medium": "#F5B942","Low": "#147D70"}
# Status Colors: 
STATUS_COLORS = {"Pending": "#C58A27","Resolved": "#269B55","In Progress":"#3081DE"}
#path:
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR=os.path.join(BASE_DIR,"assets")
def assetspath(filename):
    return os.path.join(ASSETS_DIR,filename)
#Window configuration:
def centerwindow(win,width,height):
    x=(win.winfo_screenwidth()-width)//2
    y=(win.winfo_screenheight()-height)//2
    win.geometry(f"{width}x{height}+{x}+{y}")
#Main layout:
def create_layout(win,active_page,username="user",role="role",on_logout=None,on_navigate=None):
    win.configure(fg_color=BG)
    centerwindow(win,1280,720)
    # Header
    header = ctk.CTkFrame(win,height=65,fg_color=HEADER,corner_radius=0)
    header.pack(fill="x")
    header.pack_propagate(False)
    #Name:
    Titles=ctk.CTkFrame(header,fg_color="transparent")
    Titles.pack(side="left",padx=20)
    logo_image=ctk.CTkImage(light_image=Image.open(assetspath("logo.png")),dark_image=Image.open(assetspath("logo.png")),size=(60,60))
    logo=ctk.CTkLabel(Titles,text="",image=logo_image)
    logo.pack(side="left",padx=(0,10))
    title=ctk.CTkLabel(Titles,text="CyberGuard: Incidents Reporting System",font=("Segoe UI",19),text_color=WHITE)
    title.pack(anchor="w")
    subtitle=ctk.CTkLabel(Titles,text="Incident Analysis & Decision Support",font=("Segoe UI",16),text_color=MUTED)
    subtitle.pack(padx=10,anchor="w")
    #Employee Info:
    emplogo=ctk.CTkImage(light_image=Image.open(assetspath("user_icon.png")),dark_image=Image.open(assetspath("user_icon.png")),size=(30,30))
    emp_logo=ctk.CTkLabel(header,text="",image=emplogo)
    emp_logo.place(relx=0.72,rely=0.2)
    position=ctk.CTkLabel(header,text=f"{username} - {role}",font=("Segoe UI",14,"bold"),text_color=WHITE)
    position.place(relx=0.75,rely=0.25) 
    #Logout button:
    logout_button=ctk.CTkButton(header,height=40,width=100,text="Logout",font=("Segoe UI",14,"bold"),text_color=WHITE,fg_color=HEADER,hover_color=PRIMARY_HOVER,border_width=1,border_color=PRIMARY_HOVER,command=on_logout)
    logout_button.place(relx=0.9,rely=0.2)
    #Main Body:
    body = ctk.CTkFrame(win,fg_color=BG,corner_radius=0)
    body.pack(fill="both", expand=True)
    #side bar:
    side_bar=ctk.CTkFrame(body,fg_color=HEADER,width=250,corner_radius=0)
    side_bar.pack(fill="y",side="left")
    side_bar.pack_propagate(False)

    MENU_ITEMS = {
    "Employee": ["Dashboard", "New Incident", "My Reports", "Password"],
    "Admin": ["Dashboard", "All Incidents", "Monthly Report", "Password Requests","Manage Accounts"]
}
    
    menu_items=MENU_ITEMS.get(role,MENU_ITEMS["Employee"])
    for item in menu_items:
        button=ctk.CTkButton(side_bar,text=item,font=("Segoe UI",16,"bold"),fg_color=PRIMARY if item==active_page else HEADER,text_color=WHITE,hover_color=PRIMARY,border_color=PRIMARY,border_width=2,width=200,height=60,corner_radius=8
        ,command=(lambda page=item:on_navigate(page)
        if on_navigate else None))
        button.pack(padx=(10,10),pady=10)
    #Content:
    content=ctk.CTkFrame(body,fg_color=BG,corner_radius=0)
    content.pack(fill="both",expand=True,padx=25,pady=15)
    return content