import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from b_mainlayout import *
from c_dashboard import create_dashboard
from d_newincident import create_newincident
from e_myreports import create_my_reports
from f_password import create_password
from g_admindashboard import create_admindashboard


#Main Themes:
ctk.set_widget_scaling(1.0)
ctk.set_window_scaling(1.0)
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
BG_COLOR = "#06142B"
CARD_COLOR = "#071A34"
BORDER_COLOR = "#2869A5"
BLUE = "#087BFF"
LIGHT_BLUE = "#35BFFF"
TEXT_COLOR = "#FFFFFF"
SECONDARY_TEXT = "#A9BEDD"
ENTRY_COLOR = "#0C2342"


def logout(win):
    for widget in win.winfo_children():
        widget.destroy()

    create_login_window(win)

def navigate(win, page,username,role):
    for widget in win.winfo_children():
        widget.destroy()

    if page == "Dashboard":
        if role=="Admin":
            create_admindashboard(win,username=username,role="Admin",on_navigate=lambda selected: navigate(win,selected,username,role),on_logout=lambda: logout(win))
        else:
            create_dashboard(win,username=username,role="Employee",on_navigate=lambda selected: navigate(win, selected,username,role),on_logout=lambda: logout(win))
    elif page == "New Incident":
        create_newincident(win,username=username,role=role,on_navigate=lambda selected: navigate(win, selected,username,role),on_logout=lambda: logout(win))
    elif page == "My Reports":
       create_my_reports(win,username=username,role=role,on_navigate=lambda selected: navigate(win, selected,username,role),on_logout=lambda: logout(win))
    elif page == "Password":
        create_password(win,username=username,role=role,on_navigate=lambda selected: navigate(win, selected,username,role),on_logout=lambda: logout(win))

#Window:

def centerwindow(win,width,height):
    x=(win.winfo_screenwidth()-width)//2
    y=(win.winfo_screenheight()-height)//2
    win.geometry(f"{width}x{height}+{x}+{y}")

def create_login_window(win):
    #Main Window Configuration
    win.title("Cybersecurity Incident Reporting System")
    centerwindow(win,1280,720)
    win.resizable(True,True)
    win.configure(bg="#06142B")

    canvas = tk.Canvas(win,width=1280,height=720,highlightthickness=0,bg=BG_COLOR)
    canvas.pack(fill="both", expand=True)
    # Background Image
    image_Path = assetspath("Neon Blue Cybersecurity Laptop Background.png")
    background = Image.open(image_Path)
    
    def resize_background(event):
        if event.width <= 1 or event.height <= 1:
            return
        resized_image = ImageOps.fit(background,(event.width, event.height),method=Image.Resampling.LANCZOS)
        bg_image = ImageTk.PhotoImage(resized_image)
        win.bg_image = bg_image
        canvas.itemconfig(background_id, image=bg_image)

    background_id = canvas.create_image(0, 0, anchor="nw")
    canvas.bind("<Configure>", resize_background)


    #System Name and Logo:
    logo=Image.open(assetspath("logo.png")).resize((150,150),Image.Resampling.LANCZOS)
    logo_image=ImageTk.PhotoImage(logo)
    win.logo_image = logo_image
    canvas.create_image(300,260,image=logo_image,anchor="e")
    canvas.create_text(400,240,text="CyberGuard",font=("Segoe UI",28,"bold"),fill=TEXT_COLOR,anchor="center")
    canvas.create_text(410,315,text="Incident Analysis\n & Decision Support",font=("Segoe UI",20,"bold"),fill=SECONDARY_TEXT,anchor="center")

    #Login Card:
    login_card=ctk.CTkFrame(win,width=450,height=350,corner_radius=20,fg_color=CARD_COLOR,border_width=2,border_color=BORDER_COLOR)
    login_card.place(relx=0.77,rely=0.5,anchor="center")
    login_card.pack_propagate(False)

    #Title :
    title=ctk.CTkLabel(login_card,text="Login",font=("Segoe UI",28,"bold"),text_color=TEXT_COLOR)
    title.pack(pady=(10,3))
    subtitle=ctk.CTkLabel(login_card,text="Sign In To Your Account",font=("Segoe UI",18),text_color=SECONDARY_TEXT)
    subtitle.pack(pady=(0,10))

    #Username Entry:
    username_entry = ctk.CTkEntry(login_card,width=340,height=45,placeholder_text="Username",corner_radius=10,fg_color="#102A4A",border_color="#2869A5",text_color="white",placeholder_text_color="#A8BBD3",font=("Segoe UI", 16))
    username_entry.pack(pady=10)

    #Password Entry:
    password_entry = ctk.CTkEntry(login_card,show="•",width=340,height=45,placeholder_text="Password",corner_radius=10,fg_color="#102A4A",border_color="#2869A5",text_color="white",placeholder_text_color="#A8BBD3",font=("Segoe UI", 16))
    password_entry.pack(pady=10)

    #Password Show and Hide:
    Closed=ctk.CTkImage(light_image=Image.open(assetspath("eye_closed.png")),dark_image=Image.open(assetspath("eye_closed.png")),size=(20,20))
    Opened=ctk.CTkImage(light_image=Image.open(assetspath("eye.png")),dark_image=Image.open(assetspath("eye.png")),size=(20,20))

    def password():
        if password_entry.cget("show")=="":
            password_entry.configure(show="•")
            eye_button.configure(image=Closed)
        else:
            password_entry.configure(show="")
            eye_button.configure(image=Opened)

    eye_button=ctk.CTkButton(login_card,text="",image=Closed,width=20,height=20,fg_color="transparent",hover=False,command=password)
    eye_button.place(relx=0.8,rely=0.6)

    #Forget Password:
    forgot_button=ctk.CTkButton(login_card,text="Forgot Password?",font=("Segoe UI",14),text_color="#90E0F8",fg_color="transparent")
    forgot_button.place(relx=0.35,rely=0.8)

  

    def login():
        username = username_entry.get().strip()
        password = password_entry.get()
        if not username or not password:
            messagebox.showerror("Login Error","Please enter your username and password.")
            return
        
        if username=="Admin1" and password=="888888":       
            role="Admin"
        elif username == "mohamed" and password == "123456":
            role="Employee"
        else:
            messagebox.showerror("Login Error","Invalid username or password.")
            return

        for widget in win.winfo_children():
            widget.destroy()

        navigate(win,"Dashboard",username,role)

        


    #sign in button :
    sign_in_button = ctk.CTkButton(login_card,height=30,width=200,text="Sign In",fg_color=BUTTON,border_color=TEXT,border_width=1,text_color="white",font=("Segoe UI", 16, "bold"),command=login)
    sign_in_button.pack(pady=10)


    
    return username_entry, password_entry, sign_in_button

Main_window=ctk.CTk()
create_login_window(Main_window)
Main_window.mainloop()