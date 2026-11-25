import tkinter as tk
from tkinter import messagebox
import database as db
from ui import *
from pages.adoption import PetRow


class ProfilePage(Page):
    """Screen 8: Profile - My Pets, Favorites, Settings, Help, About, Log Out"""
    nav_active = "profile"

    def build(self, **kw):
        u = self.app.user
        self.header("Profile")
        if not u:
            tk.Label(self, text="You are not logged in", bg=BG, fg=MUTED, font=F_H2).pack(pady=40)
            return button(self, "Login", lambda: self.app.show("login")).pack(padx=40, fill="x")

        top = tk.Frame(self, bg=BG); top.pack(fill="x", padx=16, pady=8)
        tk.Label(top, text="🐾", font=("Segoe UI Emoji", 26), bg=CHIP_BG, fg=PRIMARY, width=3).pack(side="left")
        t = tk.Frame(top, bg=BG); t.pack(side="left", padx=12)
        tk.Label(t, text=u["name"], font=F_H2, bg=BG, fg=TEXT).pack(anchor="w")
        tk.Label(t, text=u["email"], font=F_SMALL, bg=BG, fg=MUTED).pack(anchor="w")

        for icon, text, cmd in [
                ("🐾", "My Pets", lambda: self.app.show("pet_list", mode="mine")),
                ("♡", "Favorites", lambda: self.app.show("pet_list", mode="fav")),
                ("⚙", "Settings", lambda: messagebox.showinfo("Settings", "Coming soon")),
                ("?", "Help & Support", lambda: messagebox.showinfo("Help & Support", "support@pawlink.com")),
                ("ⓘ", "About PawLink", lambda: messagebox.showinfo("About", "PawLink v1.0\nHealthy Pets • Happier Lives"))]:
            r = tk.Frame(self, bg=BG, cursor="hand2", highlightbackground=BORDER, highlightthickness=0)
            r.pack(fill="x", padx=16, pady=1)
            tk.Label(r, text=icon, width=3, font=("Segoe UI Emoji", 13), bg=BG, fg=PRIMARY).pack(side="left", pady=9)
            tk.Label(r, text=text, font=F_BODY, bg=BG, fg=TEXT).pack(side="left")
            tk.Label(r, text="›", font=("Segoe UI", 14), bg=BG, fg=MUTED).pack(side="right")
            bind_click(r, cmd)
            tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=16)
        tk.Button(self, text="⇦  Log Out", fg=RED, bg=BG, relief="solid", bd=1, font=F_H2, cursor="hand2",
                  pady=7, command=self.logout).pack(fill="x", padx=16, pady=18)

    def logout(self):
        self.app.user = None
        self.app.show("splash")


class PetListPage(Page):
    """Helper page for 'My Pets' and 'Favorites'"""

    def build(self, mode="mine", **kw):
        self.header("My Pets" if mode == "mine" else "Favorites", back="profile")
        uid = self.app.user["id"]
        rows = db.get_listings(user_id=uid) if mode == "mine" else db.get_favorites(uid)
        sc = Scrollable(self); sc.pack(fill="both", expand=True)
        if not rows:
            tk.Label(sc.body, text="Nothing here yet", bg=BG, fg=MUTED).pack(pady=30)
        for p in rows:
            PetRow(sc.body, self.app, p).pack(fill="x", padx=14, pady=4)
