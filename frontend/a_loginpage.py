import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from frontend.b_mainlayout import *
from frontend.c_dashboard import create_dashboard
from frontend.d_newincident import create_newincident
from frontend.e_myreports import create_my_reports
from frontend.f_password import create_password
from frontend.g_admindashboard import create_admindashboard
from frontend.h_allincidents import create_allincidents
from frontend.i_monthlyreport import create_monthlyreport
from frontend.l_admin_password_requests import create_admin_password_requests
from backend.k_password_requests import (
    submit_password_request,
    get_password_requests,
    verify_recovery_code,
    reset_password
)
from backend.m_authentication import authenticate_user
from frontend.n_manage_accounts import create_manage_accounts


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


def open_recovery_page(win):
    recovery_window = ctk.CTkToplevel(win)
    recovery_window.title("CyberGuard - Password Recovery")
    recovery_window.geometry("500x650")
    recovery_window.resizable(False, False)
    recovery_window.configure(fg_color=BG_COLOR)


    ctk.CTkLabel(
        recovery_window,
        text="Password Recovery",
        font=("Segoe UI", 26, "bold"),
        text_color=TEXT_COLOR
    ).pack(pady=(35, 10))

    ctk.CTkLabel(
        recovery_window,
        text="Enter your username to request password recovery.",
        font=("Segoe UI", 13),
        text_color=SECONDARY_TEXT
    ).pack(pady=(0, 20))


    tabs = ctk.CTkTabview(
        recovery_window,
        width=420,
        height=310,
        fg_color=CARD_COLOR,
        segmented_button_fg_color=ENTRY_COLOR,
        segmented_button_selected_color=BLUE
    )
    tabs.pack(pady=10, padx=20)

    tabs.add("Request Recovery")
    tabs.add("Enter Recovery Code")

    request_tab = tabs.tab("Request Recovery")
    code_tab = tabs.tab("Enter Recovery Code")

    request_username = ctk.CTkEntry(
        request_tab,
        width=320,
        height=40,
        placeholder_text="Username",
        fg_color=ENTRY_COLOR,
        border_color=BORDER_COLOR
    )
    request_username.pack(pady=(15, 10))


    def send_recovery_request():
        username = request_username.get().strip()

        if not username:
            messagebox.showwarning(
                "Missing Username",
                "Please enter your username.",
                parent=recovery_window
            )
            return

        try:
            submit_password_request(
                username,
                request_type="Reset"
            )
        except Exception as error:
            print(f"Recovery request error: {error}")

            messagebox.showerror(
                "Error",
                "Unable to process your request.",
                parent=recovery_window
            )
            return

        messagebox.showinfo(
            "Request Received",
            "If this account exists, your recovery request "
            "will be reviewed by the administrator.",
            parent=recovery_window
        )
    ctk.CTkButton(
        request_tab,
        text="Submit Request",
        width=200,
        height=40,
        fg_color=BLUE,
        command=send_recovery_request
    ).pack(pady=15)

    code_username = ctk.CTkEntry(
        code_tab,
        width=320,
        height=40,
        placeholder_text="Username",
        fg_color=ENTRY_COLOR,
        border_color=BORDER_COLOR
    )
    code_username.pack(pady=(10, 8))

    recovery_code = ctk.CTkEntry(
        code_tab,
        width=320,
        height=40,
        placeholder_text="6-digit Recovery Code",
        fg_color=ENTRY_COLOR,
        border_color=BORDER_COLOR
    )
    recovery_code.pack(pady=8)
    new_password_entry = ctk.CTkEntry(
        code_tab,
        width=320,
        height=40,
        placeholder_text="New Password",
        show="•",
        fg_color=ENTRY_COLOR,
        border_color=BORDER_COLOR
    )

    confirm_password_entry = ctk.CTkEntry(
        code_tab,
        width=320,
        height=40,
        placeholder_text="Confirm New Password",
        show="•",
        fg_color=ENTRY_COLOR,
        border_color=BORDER_COLOR
    )

    def check_recovery_code():
        username = code_username.get().strip()
        code = recovery_code.get().strip()

        if not username or not code:
            messagebox.showwarning(
                "Missing Information",
                "Please enter your username and recovery code.",
                parent=recovery_window
            )
            return

        if len(code) != 6 or not code.isascii() or not code.isdigit():
            messagebox.showerror(
                "Invalid Code",
                "Recovery code must contain exactly 6 digits.",
                parent=recovery_window
            )
            return

        try:
            verified = verify_recovery_code(username, code)
        except Exception:
            messagebox.showerror(
                "Error",
                "Unable to verify recovery code.",
                parent=recovery_window
            )
            return

        if verified:
            messagebox.showinfo(
                "Verification Successful",
                "Enter your new password.",
                parent=recovery_window
            )

            code_username.configure(state="disabled")
            recovery_code.configure(state="disabled")
            verify_button.configure(state="disabled")

            new_password_entry.pack(pady=8)
            confirm_password_entry.pack(pady=8)
            reset_button.pack(pady=10)

        else:
            messagebox.showerror(
                "Verification Failed",
                "Invalid, expired, or locked recovery code.",
                parent=recovery_window
            )
    def complete_password_reset():
        username = code_username.get().strip()
        code = recovery_code.get().strip()
        new_password = new_password_entry.get()
        confirm_password = confirm_password_entry.get()

        if not new_password or not confirm_password:
            messagebox.showwarning(
                "Missing Fields",
                "Please enter and confirm your new password.",
                parent=recovery_window
            )
            return

        if new_password != confirm_password:
            messagebox.showerror(
                "Password Mismatch",
                "The passwords do not match.",
                parent=recovery_window
            )
            return

        try:
            success, message = reset_password(
                username,
                code,
                new_password
            )
        except Exception:
            messagebox.showerror(
                "Error",
                "Unable to reset your password.",
                parent=recovery_window
            )
            return

        if success:
            messagebox.showinfo(
                "Password Reset Successful",
                "You can now log in using your new password.",
                parent=recovery_window
            )

            recovery_window.destroy()

        else:
            messagebox.showerror(
                "Password Reset Failed",
                message,
                parent=recovery_window
            )

    verify_button = ctk.CTkButton(
        code_tab,
        text="Verify Code",
        width=200,
        height=40,
        fg_color=BLUE,
        command=check_recovery_code
    )
    verify_button.pack(pady=15)
    reset_button = ctk.CTkButton(
        code_tab,
        text="Reset Password",
        width=200,
        height=40,
        fg_color=BLUE,
        command=complete_password_reset
    )
    ctk.CTkButton(
        recovery_window,
        text="Cancel",
        width=180,
        fg_color="transparent",
        border_width=1,
        border_color=BORDER_COLOR,
        command=recovery_window.destroy
    ).pack(pady=10)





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


    elif page == "Password Requests" and role == "Admin":
        create_admin_password_requests(
            win,
            username=username,
            role=role,
            on_navigate=lambda selected: navigate(win, selected, username, role),
            on_logout=lambda: logout(win)
        )


    elif page == "Password":
        create_password(win,username=username,role=role,on_navigate=lambda selected: navigate(win, selected,username,role),on_logout=lambda: logout(win))
    elif page == "All Incidents" and role == "Admin":
        create_allincidents(
            win,
            username=username,
            role=role,
            on_navigate=lambda selected: navigate(win, selected, username, role),
            on_logout=lambda: logout(win)
        )
    elif page == "Monthly Report" and role == "Admin":
        create_monthlyreport(
            win,
            username=username,
            role=role,
            on_navigate=lambda selected: navigate(win, selected, username, role),
            on_logout=lambda: logout(win)
        )
    elif page == "Manage Accounts" and role == "Admin":
        create_manage_accounts(
            win,
            username=username,
            role=role,
            on_navigate=lambda selected: navigate(
                win, selected, username, role
            ),
            on_logout=lambda: logout(win)
        )

#Window:

def centerwindow(win,width,height):
    x=(win.winfo_screenwidth()-width)//2
    y=(win.winfo_screenheight()-height)//2
    win.geometry(f"{width}x{height}+{x}+{y}")

def create_login_window(win):
    for widget in list(win.winfo_children()):
     widget.destroy()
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
    forgot_button = ctk.CTkButton(
    login_card,
    text="Forgot Password?",
    font=("Segoe UI", 14),
    text_color="#90E0F8",
    fg_color="transparent",
    command=lambda: open_recovery_page(win)
)
    forgot_button.place(relx=0.35,rely=0.8)



 ## function by Mohamed for backend authentication

    def login():
        username = username_entry.get().strip()   #| Reading User Input
        password = password_entry.get()

        if not username or not password:          #input validation
            messagebox.showerror(
                "Login Error",
                "Please enter your username and password."
            )
            return

        try:
            user, error = authenticate_user(username, password)   #4 Calling Backend Authentication
        except Exception:
            messagebox.showerror(
                "Login Error",
                "Unable to complete login. Please try again."      #5 exception handling
            )
            return

        if error:
            messagebox.showerror("Login Error", error)
            return

        navigate(win, "Dashboard", user["username"], user["role"])


    sign_in_button = ctk.CTkButton(
        login_card,
        height=30,
        width=200,
        text="Sign In",
        fg_color=BUTTON,
        border_color=TEXT,
        border_width=1,
        text_color="white",
        font=("Segoe UI", 16, "bold"),
        command=login
    )
    sign_in_button.pack(pady=10)

    return username_entry, password_entry, sign_in_button


def main():
    win = ctk.CTk()
    create_login_window(win)
    win.mainloop()


if __name__ == "__main__":
    main()
