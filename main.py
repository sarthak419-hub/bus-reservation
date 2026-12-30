import tkinter as tk
from tkinter import messagebox
import database, authentication, passenger, admin
from ui import *

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Bus Reservation and Management System")
        self.geometry("1100x720"); self.minsize(950, 650); self.configure(bg=LIGHT)
        self.user = None
        self.welcome()

    def clear(self):
        for w in self.winfo_children(): w.destroy()

    def page(self, title):
        self.clear()
        tk.Label(self, text=title, bg=NAVY, fg=WHITE, font=("Segoe UI", 22, "bold"), pady=30).pack(fill="x", pady=(0, 40))

    def welcome(self):
        self.user = None
        self.page("🚌 Smart Bus Reservation System")
        for text, cmd in [("Passenger Login", self.login), ("Register", self.register), ("Admin Login", self.admin_login)]:
            button(self, text, cmd).pack(pady=8, ipadx=30)

    def login(self):
        self.page("Passenger Login")
        email, password = form(self, ["Email", "Password"])
        def go():
            self.user = authentication.login(email.get().strip(), password.get())
            if not self.user: raise ValueError("Wrong email or password.")
            passenger.search(self)
        button(self, "Login", go).pack(pady=8)
        button(self, "Back", self.welcome, NAVY).pack()

    def register(self):
        self.page("Create Account")
        entries = form(self, ["Name", "Email", "Phone", "Password"])
        def go():
            authentication.register(*[e.get().strip() for e in entries])
            messagebox.showinfo("Done", "Registration successful. Please log in.")
            self.login()
        button(self, "Register", go).pack(pady=8)
        button(self, "Back", self.welcome, NAVY).pack()

    def admin_login(self):
        self.page("Administrator Login")
        name, password = form(self, ["Username", "Password"])
        def go():
            if not authentication.admin_login(name.get().strip(), password.get()): raise ValueError("Wrong username or password.")
            admin.dashboard(self)
        button(self, "Login", go).pack(pady=8)
        button(self, "Back", self.welcome, NAVY).pack()

if __name__ == "__main__":
    database.init()
    App().mainloop()
