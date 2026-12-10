import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from frontend.b_mainlayout import *
from backend.o_incident_management import create_incident

def create_newincident(win,username="user",role="role",on_navigate=None, on_logout=None):
    win.title("Report New Incident")
    content = create_layout(win,username=username,role=role,active_page="New Incident",on_navigate=on_navigate,on_logout=on_logout)

    #Title frame:
    Title_frame=ctk.CTkFrame(content,fg_color="transparent")
    Title_frame.pack(anchor="w",pady=5)
    #blue line:
    blueline=ctk.CTkFrame(Title_frame,width=7,height=30,fg_color="blue",corner_radius=3)
    blueline.pack(side="left",anchor="w",padx=(0,5))
    #Welcome Message:
    tabname=ctk.CTkLabel(Title_frame,text="Report New Incident",font=("Arial",30,"bold"),text_color=WHITE)
    tabname.pack(anchor="w",pady=(0))
    #submessage:
    sub=ctk.CTkLabel(content,text="Submit A New Cyber Security Incident Report",text_color=MUTED,font=("Segoe UI",16))
    sub.pack(anchor="w",padx=10,pady=(5,20))

    #Frame:
    incidents_frame=ctk.CTkFrame(content,fg_color="transparent")
    incidents_frame.pack(fill="both",expand=True)
    #Type:
    lable=ctk.CTkLabel(incidents_frame,text="Incident Type",text_color=WHITE,font=("Segoe UI",20,"bold"))
    lable.pack(anchor="w",padx=10,pady=5)
    incident_type=ctk.CTkComboBox(incidents_frame,values=["Phishing","Malware","Unauthorized Access","Other"],font=("Segoe UI",14,"bold"),width=380,
    height=40,fg_color=BG,border_color=BORDER,button_color=BORDER,button_hover_color=PRIMARY_HOVER,text_color=WHITE,dropdown_fg_color=CARD,dropdown_font=("Segoe UI",14,"bold"),dropdown_text_color=WHITE,) 
    incident_type.pack(anchor="w", padx=10)

    #Impact:
    ImpactLable=ctk.CTkLabel(incidents_frame,text="Impact Level",text_color=WHITE,font=("Segoe UI",20,"bold"))
    ImpactLable.pack(anchor="w",padx=10,pady=10)
    impact=tk.StringVar(value="Low")
    Impact_frame=ctk.CTkFrame(incidents_frame,fg_color="transparent",border_color=BORDER,border_width=2,corner_radius=10,width=380,height=130)
    Impact_frame.pack(anchor="w",padx=10,pady=5)
    Impact_frame.pack_propagate(False)
    for level in ["Low","Medium","High"]:
        levels=ctk.CTkRadioButton(Impact_frame,text=level,text_color=WHITE,font=("Segoe UI",15,"bold"),variable=impact,value=level,fg_color="blue")
        levels.pack(anchor="w",padx=10,pady=10)
    #Description:
    description_lable=ctk.CTkLabel(incidents_frame,text="Description",text_color=WHITE,font=("Segoe UI",20,"bold"))
    description_lable.pack(anchor="w",padx=10,pady=(10,5))
    description=ctk.CTkTextbox(incidents_frame,width=380,height=100,fg_color="transparent",border_color=BORDER,border_width=2,text_color=WHITE,font=("Segoe UI",17))
    description.pack(anchor="w",padx=10,pady=10)

    def submit_incident():
        selected_type = incident_type.get().strip()
        selected_impact = impact.get()
        incident_description = description.get("1.0", "end-1c").strip()

        if not selected_type:
            messagebox.showerror("Validation Error","Please select an incident type.")
            return

        if not selected_impact:
            messagebox.showerror("Validation Error","Please select an impact level.")
            return
        if not incident_description:
            messagebox.showerror("Validation Error","Please enter an incident description.")
            return
        try:
            success, message = create_incident(
                username,
                selected_type,
                selected_impact,
                incident_description
            )

            if success:
                messagebox.showinfo("Success", message)
                description.delete("1.0", "end")
            else:
                messagebox.showerror("Submission Failed", message)

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                "Unable to submit incident. Please try again."
            )


    #Submit Button:
    submit_button=ctk.CTkButton(incidents_frame,width=300,height=40,text="Submit Incident",text_color=WHITE,fg_color=BUTTON,corner_radius=10,font=("Segoe UI",15,"bold"),border_color=TEXT,border_width=1,command=submit_incident)
    submit_button.pack(anchor="w",padx=55,pady=10) 
    cyberimage=ctk.CTkImage(light_image=Image.open(assetspath("Neon Cybersecurity Shield Workspace.png")),dark_image=Image.open(assetspath("Neon Cybersecurity Shield Workspace.png")),size=(580,450))
    image_lable=ctk.CTkLabel(content,text="",image=cyberimage)
    image_lable.place(relx=0.7,rely=0.5,anchor="center")
#Main Window:

if __name__ == "__main__":
    app = ctk.CTk()
    create_newincident(app)
    app.mainloop()
