import tkinter as tk
from tkinter import ttk
import database as db
from ui import *


class AdoptionPage(Page):
    """Screen 5: Adoption listings - search + filters (Use case: View Adoption Listings)"""
    nav_active = "adoption"

    def build(self, **kw):
        def plus(h):
            tk.Button(h, text="＋ Add", bg=PRIMARY, fg=WHITE, relief="flat", cursor="hand2", font=F_SMALL,
                      command=lambda: self.app.require_login("add_pet")).pack(side="right")
        self.header("Adoption", right=plus)
        self.search = entry(self); self.search.pack(fill="x", padx=14, ipady=7)
        self.search.bind("<KeyRelease>", lambda e: self.refresh())

        f = tk.Frame(self, bg=BG); f.pack(fill="x", padx=14, pady=8)
        self.type = ttk.Combobox(f, state="readonly", width=9, values=["All Types", "Cat", "Dog", "Other"])
        self.age = ttk.Combobox(f, state="readonly", width=11, values=["All Ages", "Under 1 year", "1 - 3 years", "Over 3 years"])
        self.loc = ttk.Combobox(f, state="readonly", width=13, values=["All Locations"] + db.get_locations())
        for cb in (self.type, self.age, self.loc):
            cb.current(0); cb.pack(side="left", padx=(0, 5))
            cb.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        self.list = Scrollable(self); self.list.pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        for w in self.list.body.winfo_children():
            w.destroy()
        t, a, l = self.type.get(), self.age.get(), self.loc.get()
        rows = db.get_listings(self.search.get().strip(), None if t == "All Types" else t,
                               None if a == "All Ages" else a, None if l == "All Locations" else l)
        if not rows:
            tk.Label(self.list.body, text="No pets found", bg=BG, fg=MUTED).pack(pady=30)
        for p in rows:
            PetRow(self.list.body, self.app, p).pack(fill="x", padx=14, pady=4)


class PetRow(tk.Frame):
    def __init__(self, parent, app, pet):
        super().__init__(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, cursor="hand2")
        tk.Label(self, image=user_image(pet["image_path"], (70, 70)), bg=WHITE).pack(side="left", padx=8, pady=8)
        info = tk.Frame(self, bg=WHITE); info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=pet["name"], font=F_H2, bg=WHITE, fg=TEXT).pack(anchor="w")
        tk.Label(info, text=f"📍 {pet['type']} • {db.age_text(pet['age'])}", font=F_SMALL, bg=WHITE, fg=MUTED).pack(anchor="w")
        tk.Label(info, text=pet["location"], font=F_SMALL, bg=WHITE, fg=MUTED).pack(anchor="w")
        tk.Label(info, text=pet["description"], font=("Segoe UI", 8), bg=WHITE, fg=TEXT, wraplength=190,
                 justify="left").pack(anchor="w")
        tk.Label(self, text="›", font=("Segoe UI", 16), bg=WHITE, fg=MUTED).pack(side="right", padx=8)
        bind_click(self, lambda: app.show("pet_details", pet_id=pet["id"]))
