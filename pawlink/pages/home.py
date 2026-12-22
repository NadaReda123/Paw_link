import tkinter as tk
import database as db
from ui import *


class HomePage(Page):
    """Screen 2: Home - welcome, Find a Vet Clinic / Adopt a Pet, Nearby Clinics"""
    nav_active = "home"

    def build(self, **kw):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=14, pady=(12, 0))
        tk.Label(top, text="PawLink", font=F_TITLE, fg=PRIMARY, bg=BG).pack(side="left")

        hero = tk.Frame(self, bg=WHITE)
        hero.pack(fill="x", padx=14, pady=8)
        txt = tk.Frame(hero, bg=WHITE); txt.pack(side="left", padx=10, pady=10)
        tk.Label(txt, text="Welcome to PawLink!", font=F_H1, fg=PRIMARY, bg=WHITE).pack(anchor="w")
        tk.Label(txt, text="Your one-stop place for\nveterinary clinics\nand pet adoption.", font=F_SMALL,
                 fg=TEXT, bg=WHITE, justify="left").pack(anchor="w")
        tk.Label(hero, image=load_image("home_hero.png", (110, 106)), bg=WHITE).pack(side="right")

        row = tk.Frame(self, bg=BG); row.pack(fill="x", padx=14, pady=4)
        for col, (icon, title, sub, target) in enumerate([
                ("🩺", "Find a\nVet Clinic", "Search for nearby clinics and\nfilter by service or location", "clinics"),
                ("🏠", "Adopt a Pet", "Give a pet a new home", "adoption")]):
            c = card(row, True); c.grid(row=0, column=col, sticky="nsew", padx=4)
            row.columnconfigure(col, weight=1)
            tk.Label(c, text=icon, font=("Segoe UI Emoji", 24), bg=WHITE, fg=PRIMARY).pack(pady=(10, 0))
            tk.Label(c, text=title, font=F_H2, bg=WHITE, fg=PRIMARY).pack()
            tk.Label(c, text=sub, font=("Segoe UI", 8), bg=WHITE, fg=MUTED, wraplength=140).pack(pady=(2, 10), padx=6)
            bind_click(c, lambda t=target: self.app.show(t))

        h = tk.Frame(self, bg=BG); h.pack(fill="x", padx=14, pady=(10, 2))
        tk.Label(h, text="Nearby Clinics", font=F_H2, bg=BG, fg=TEXT).pack(side="left")
        v = tk.Button(h, text="View all →", bg=BG, fg=PRIMARY, relief="flat", bd=0, cursor="hand2",
                      font=F_SMALL, command=lambda: self.app.show("clinics"))
        v.pack(side="right")
        for c in db.get_clinics(limit=2):
            ClinicRow(self, self.app, c).pack(fill="x", padx=14, pady=3)


class ClinicRow(tk.Frame):
    """Reusable clinic card (used on Home and Clinics list)"""

    def __init__(self, parent, app, clinic, show_services=False):
        super().__init__(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, cursor="hand2")
        tk.Label(self, image=load_image(clinic["image_path"], (62, 62)), bg=WHITE).pack(side="left", padx=8, pady=8)
        info = tk.Frame(self, bg=WHITE); info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=clinic["name"], font=F_H2, bg=WHITE, fg=TEXT).pack(anchor="w")
        tk.Label(info, text=f"📍 {clinic['address']}, {clinic['city']}", font=F_SMALL, bg=WHITE, fg=MUTED).pack(anchor="w")
        r = tk.Frame(info, bg=WHITE); r.pack(anchor="w")
        tk.Label(r, text="★", fg=STAR, bg=WHITE).pack(side="left")
        tk.Label(r, text=f" {clinic['rating']} ({clinic['reviews']})", font=F_SMALL, bg=WHITE, fg=MUTED).pack(side="left")
        if show_services:
            ch = tk.Frame(info, bg=WHITE); ch.pack(anchor="w", pady=2)
            for s in clinic["services"][:3]:
                chip(ch, s).pack(side="left", padx=1)
        tk.Label(self, text="›", font=("Segoe UI", 16), bg=WHITE, fg=MUTED).pack(side="right", padx=8)
        bind_click(self, lambda: app.show("clinic_details", clinic_id=clinic["id"]))
