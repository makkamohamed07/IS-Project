import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from frontend.b_mainlayout import *
from backend.m_authentication import change_password

def create_password(win, username="user", role="role", on_navigate=None, on_logout=None):
    win.title("Password")
    content=create_layout(win,active_page="Password",username=username,role=role,on_navigate=on_navigate,on_logout=on_logout)
    #Title frame:
    Title_frame=ctk.CTkFrame(content,fg_color="transparent")
    Title_frame.pack(anchor="w",pady=5)
    #blue line:
    blueline=ctk.CTkFrame(Title_frame,width=7,height=30,fg_color="blue",corner_radius=3)
    blueline.pack(side="left",anchor="w",padx=(0,5))
    #Welcome Message:
    tabname=ctk.CTkLabel(Title_frame,text="Change Password",font=("Arial",30,"bold"),text_color=WHITE)
    tabname.pack(anchor="w",pady=(0))
    #submessage:
    sub=ctk.CTkLabel(content,text="Update Your Account Password",text_color=MUTED,font=("Segoe UI",16))
    sub.pack(anchor="w",padx=10,pady=(5,20))

    #Password settings:
    closed=ctk.CTkImage(light_image=Image.open(assetspath("eye_closed.png")),dark_image=Image.open(assetspath("eye_closed.png")),size=(20,20))
    opened=ctk.CTkImage(light_image=Image.open(assetspath("eye.png")),dark_image=Image.open(assetspath("eye.png")),size=(20,20))
    #Password Show and Hide:
    def password(entry,eyebutton):
        if entry.cget("show")=="":
            entry.configure(show="•")
            eyebutton.configure(image=closed)
        else:
            entry.configure(show="")
            eyebutton.configure(image=opened)

    #current:
    current_title=ctk.CTkLabel(content,text="Current Password",text_color=WHITE,font=("Segoe UI",20,"bold"))
    current_title.pack(anchor="w",padx=10)
    current_entry=ctk.CTkEntry(content,width=500,height=45,placeholder_text="Enter current password",text_color=TEXT,font=("Segoe UI",15),corner_radius=10,border_color=BORDER,border_width=2,fg_color=CARD,show="•")
    current_entry.pack(anchor="w",padx=10,pady=(10,20))
    current_eye_button=ctk.CTkButton(content,text="",width=20,height=20,image=closed,fg_color="transparent",hover=False,command=lambda:password(current_entry,current_eye_button))
    current_eye_button.place(relx=0.48,rely=0.3)

    #New:
    new_title=ctk.CTkLabel(content,text="New Password",text_color=WHITE,font=("Segoe UI",20,"bold"))
    new_title.pack(anchor="w",padx=10)
    new_entry=ctk.CTkEntry(content,width=500,height=45,placeholder_text="Enter new password",text_color=TEXT,font=("Segoe UI",15),corner_radius=10,border_color=BORDER,border_width=2,fg_color=CARD,show="•")
    new_entry.pack(anchor="w",padx=10,pady=(10,20))
    new_eye_button=ctk.CTkButton(content,text="",width=20,height=20,image=closed,fg_color="transparent",hover=False,command=lambda:password(new_entry,new_eye_button))
    new_eye_button.place(relx=0.48,rely=0.46)
    
    #confirm:
    confirm_title=ctk.CTkLabel(content,text="Confirm New Password",text_color=WHITE,font=("Segoe UI",20,"bold"))
    confirm_title.pack(anchor="w",padx=10)
    confirm_entry=ctk.CTkEntry(content,width=500,height=45,placeholder_text="Confirm new password",text_color=TEXT,font=("Segoe UI",15),corner_radius=10,border_color=BORDER,border_width=2,fg_color=CARD,show="•")
    confirm_entry.pack(anchor="w",padx=10,pady=(10,20))
    confirm_eye_button=ctk.CTkButton(content,text="",width=20,height=20,image=closed,fg_color="transparent",hover=False,command=lambda: password(confirm_entry, confirm_eye_button))
    confirm_eye_button.place(relx=0.48,rely=0.63)
    
    #Button frame:
    button_frame=ctk.CTkFrame(content,fg_color="transparent")
    button_frame.pack(fill="x",padx=10,pady=40)
    button_frame.pack_propagate(False)

   
    def update_password():
        current_password = current_entry.get()
        new_password = new_entry.get()
        confirm_password = confirm_entry.get()

        if not current_password or not new_password or not confirm_password:
            messagebox.showwarning(
                "Missing Fields",
                "Please fill in all password fields."
            )
            return

        if new_password != confirm_password:
            messagebox.showerror(
                "Password Mismatch",
                "New password and confirmation do not match."
            )
            return

        if new_password == current_password:
            messagebox.showwarning(
                "Invalid Password",
                "New password must be different from your current password."
            )
            return

        import re

        if (
            len(new_password) < 8
            or not re.search(r"[A-Z]", new_password)
            or not re.search(r"[a-z]", new_password)
            or not re.search(r"[0-9]", new_password)
            or not re.search(r"[^A-Za-z0-9]", new_password)
        ):
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters, "
                "one uppercase letter, one lowercase letter, "
                "one number and one special character."
            )
            return

        try:
            success, message = change_password(
                username,
                current_password,
                new_password
            )
        except Exception:
            messagebox.showerror(
                "Error",
                "Unable to change password."
            )
            return

        if success:
            messagebox.showinfo(
                "Success",
                "Password changed successfully."
            )

            current_entry.delete(0, "end")
            new_entry.delete(0, "end")
            confirm_entry.delete(0, "end")

        else:
            messagebox.showerror(
                "Password Change Failed",
                message
            )



    
    #update password button:

    update_password_button = ctk.CTkButton(
        button_frame,
        width=300,
        height=40,
        text="Change Password",
        text_color=WHITE,
        font=("Segoe UI", 18, "bold"),
        fg_color=BUTTON,
        border_color=TEXT,
        border_width=1,
        command=update_password
    )
    update_password_button.place(relx=0.09, rely=0.2)
    
    #password requirements:
    req_frame=ctk.CTkFrame(content,fg_color=HEADER,corner_radius=10,border_color=BORDER,border_width=2,width=350,height=350)
    req_frame.place(anchor="center",relx=0.8,rely=0.35)
    req_frame.pack_propagate(False)
    blueline=ctk.CTkFrame(req_frame,width=7,height=20,fg_color="blue",corner_radius=3)
    blueline.place(relx=0.025,rely=0.025)
    tabname=ctk.CTkLabel(req_frame,text="Password Requirements",font=("Segoe UI",18,"bold"),text_color=WHITE)
    tabname.pack(anchor="w",padx=20,pady=5)
    requirements=["At least 8 characters","At least one uppercase letter","At least one lowercase letter","At least one number","At least one special character"]
    for req in requirements:
        req_lable=ctk.CTkLabel(req_frame,text="✓ "+req,text_color=WHITE,font=("Segoe UI",20))
        req_lable.pack(anchor="w",padx=20,pady=15)

#Main Window:
if __name__ == "__main__":
    app = ctk.CTk()
    create_password(app)
    app.mainloop()