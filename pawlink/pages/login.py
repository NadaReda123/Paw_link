import tkinter as tk
from tkinter import messagebox
import database as db
from ui import *


class LoginPage(Page):
    """Login / Register  (Use case: Login; Sequence: Admin Login & Manage Clinic)"""

    def build(self, **kw):
        self.mode = "login"
        self.header("Login", back="splash")
        tk.Label(self, image=load_image("logo.png", (80, 66)), bg=BG).pack(pady=(10, 4))
        self.form = tk.Frame(self, bg=BG)
        self.form.pack(fill="x", padx=30)
        self.render()

    def render(self):
        for w in self.form.winfo_children():
            w.destroy()
        reg = self.mode == "register"
        if reg:
            tk.Label(self.form, text="Full name", bg=BG, fg=TEXT, font=F_H2).pack(anchor="w")
            self.name = entry(self.form); self.name.pack(fill="x", ipady=6, pady=(2, 8))
        tk.Label(self.form, text="Email", bg=BG, fg=TEXT, font=F_H2).pack(anchor="w")
        self.email = entry(self.form); self.email.pack(fill="x", ipady=6, pady=(2, 8))
        tk.Label(self.form, text="Password", bg=BG, fg=TEXT, font=F_H2).pack(anchor="w")
        self.pw = entry(self.form, show="•"); self.pw.pack(fill="x", ipady=6, pady=(2, 14))
        button(self.form, "Create account" if reg else "Login", self.submit).pack(fill="x")
        t = "Already have an account? Login" if reg else "New here? Create an account"
        tk.Button(self.form, text=t, bg=BG, fg=PRIMARY, relief="flat", bd=0, cursor="hand2", font=F_BODY,
                  command=self.toggle).pack(pady=10)

    def toggle(self):
        self.mode = "register" if self.mode == "login" else "login"
        self.render()

    def submit(self):
        email, pw = self.email.get().strip(), self.pw.get()
        if not email or not pw:
            return messagebox.showwarning("PawLink", "Please fill in all fields.")
        if self.mode == "register":
            name = self.name.get().strip()
            if not name:
                return messagebox.showwarning("PawLink", "Please enter your name.")
            if not db.register(name, email, pw):
                return messagebox.showerror("PawLink", "This email is already registered.")
            messagebox.showinfo("PawLink", "Account created. Please login.")
            self.mode = "login"; self.render(); return
        user = db.authenticate(email, pw)
        if not user:
            return messagebox.showerror("PawLink", "Wrong email or password.")
        self.app.user = user
        self.app.show("admin" if user["role"] == "admin" else "home")
