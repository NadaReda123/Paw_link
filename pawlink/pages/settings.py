import tkinter as tk
from tkinter import messagebox
import database as db
from ui import *


class SettingsPage(Page):
    """Settings: change display name and password"""

    def build(self, **kw):
        self.header("Settings", back="profile")
        u = self.app.user
        if not u:
            tk.Label(self, text="You are not logged in", bg=BG, fg=MUTED, font=F_H2).pack(pady=40)
            return button(self, "Login", lambda: self.app.show("login")).pack(padx=40, fill="x")

        # ---- account card (name + email)
        self.section("Account")
        box = card(self); box.pack(fill="x", padx=16)
        inner = tk.Frame(box, bg=WHITE); inner.pack(fill="x", padx=12, pady=10)
        self.field(inner, "Full name")
        self.name = entry(inner); self.name.pack(fill="x", ipady=6)
        self.name.insert(0, u["name"])
        self.field(inner, "Email (cannot be changed)")
        tk.Label(inner, text=u["email"], bg=WHITE, fg=MUTED, font=F_BODY).pack(anchor="w", pady=(0, 8))
        button(inner, "Save name", self.save_name).pack(fill="x")

        # ---- password card
        self.section("Change password")
        box = card(self); box.pack(fill="x", padx=16)
        inner = tk.Frame(box, bg=WHITE); inner.pack(fill="x", padx=12, pady=10)
        self.pw = {}
        for key, label in [("old", "Current password"), ("new", "New password (6+ characters)"),
                           ("again", "Confirm new password")]:
            self.field(inner, label)
            self.pw[key] = entry(inner, show="\u2022")
            self.pw[key].pack(fill="x", ipady=6)
        button(inner, "Update password", self.save_password).pack(fill="x", pady=(12, 0))

    def section(self, text):
        tk.Label(self, text=text, font=F_H2, bg=BG, fg=PRIMARY).pack(anchor="w", padx=16, pady=(12, 4))

    def field(self, parent, text):
        tk.Label(parent, text=text, font=F_SMALL, bg=WHITE, fg=TEXT).pack(anchor="w", pady=(6, 2))

    def save_name(self):
        try:
            self.app.user = db.update_name(self.app.user, self.name.get())
        except (PermissionError, ValueError) as e:
            return messagebox.showwarning("Settings", str(e))
        messagebox.showinfo("Settings", "Name updated")

    def save_password(self):
        old, new, again = (self.pw[k].get() for k in ("old", "new", "again"))
        if new != again:
            return messagebox.showwarning("Settings", "Passwords do not match")
        try:
            self.app.user = db.change_password(self.app.user, old, new)
        except (PermissionError, ValueError) as e:
            return messagebox.showwarning("Settings", str(e))
        for e in self.pw.values():
            e.delete(0, "end")
        messagebox.showinfo("Settings", "Password updated")
