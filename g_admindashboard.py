import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image,ImageTk,ImageOps
import os
from b_mainlayout import *

def create_admindashboard(win):
    win.title("Admin Dashboard")
    content=create_layout(win,active_page="Dashboard",role="Admin",username="Admin1")
app=ctk.CTk()
create_admindashboard(app)
app.mainloop()