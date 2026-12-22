import tkinter as tk
from tkinter import messagebox
import database as db
from ui import *


class ClinicDetailsPage(Page):
    """Screen 4: Clinic details (+ <<extend>> Contact Clinic)"""

    def build(self, clinic_id=None, **kw):
        c = db.get_clinic(clinic_id)
        if not c:
            return tk.Label(self, text="Clinic not found").pack()
        tk.Label(self, image=load_image("clinic_happy_paws_banner.png", (360, 118)) if c["image_path"] == "clinic_happy_paws.png"
                 else load_image(c["image_path"], (360, 130)), bg=BG).pack()
        tk.Button(self, text="←", bg=WHITE, fg=PRIMARY, relief="flat", font=("Segoe UI", 14), cursor="hand2",
                  command=lambda: self.app.show("clinics")).place(x=8, y=8)

        body = tk.Frame(self, bg=BG); body.pack(fill="both", expand=True, padx=16, pady=8)
        tk.Label(body, text=c["name"], font=F_H1, bg=BG, fg=TEXT).pack(anchor="w")
        r = tk.Frame(body, bg=BG); r.pack(anchor="w")
        tk.Label(r, text="★", fg=STAR, bg=BG).pack(side="left")
        tk.Label(r, text=f" {c['rating']} ({c['reviews']} reviews)", bg=BG, fg=MUTED, font=F_SMALL).pack(side="left")
        tk.Label(body, text=f"📍 {c['address']}, {c['city']}", bg=BG, fg=MUTED, font=F_BODY).pack(anchor="w", pady=2)

        acts = tk.Frame(body, bg=BG); acts.pack(fill="x", pady=8)
        for i, (icon, label, msg) in enumerate([("📞", "Call", f"Calling {c['phone']} ..."),
                                                ("💬", "Message", f"Opening chat with {c['name']} ..."),
                                                ("🗺", "Map", f"Showing {c['name']} on map ...")]):
            f = tk.Frame(acts, bg=BG, cursor="hand2"); f.grid(row=0, column=i, sticky="ew"); acts.columnconfigure(i, weight=1)
            tk.Label(f, text=icon, font=("Segoe UI Emoji", 16), bg=CHIP_BG, fg=PRIMARY, width=3).pack()
            tk.Label(f, text=label, font=F_SMALL, bg=BG, fg=TEXT).pack()
            bind_click(f, lambda m=msg: messagebox.showinfo("PawLink", m))

        tk.Label(body, text="Services", font=F_H2, bg=BG, fg=TEXT).pack(anchor="w", pady=(6, 2))
        ch = tk.Frame(body, bg=BG); ch.pack(anchor="w")
        for i, s in enumerate(c["services"]):
            chip(ch, s).grid(row=i // 3, column=i % 3, padx=2, pady=2, sticky="w")

        tk.Label(body, text="Working Hours", font=F_H2, bg=BG, fg=TEXT).pack(anchor="w", pady=(10, 2))
        for part in (c["working_hours"] or "").split("|"):
            tk.Label(body, text=part.strip(), font=F_BODY, bg=BG, fg=TEXT).pack(anchor="w")

        button(self, "Contact Clinic", lambda: messagebox.showinfo(
            "Contact Clinic", f"{c['name']}\n📞 {c['phone']}")).pack(side="bottom", fill="x", padx=16, pady=12)
