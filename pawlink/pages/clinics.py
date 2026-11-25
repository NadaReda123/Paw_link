import tkinter as tk
from tkinter import ttk
import database as db
from ui import *
from pages.home import ClinicRow


class ClinicsPage(Page):
    """Screen 3: Vet Clinics - search + filter by service/area (Use cases: View/Search/Filter Clinics)"""
    nav_active = "clinics"

    def build(self, **kw):
        self.header("Vet Clinics")
        self.search = entry(self); self.search.pack(fill="x", padx=14, ipady=7)
        self.search.bind("<KeyRelease>", lambda e: self.refresh())

        f = tk.Frame(self, bg=BG); f.pack(fill="x", padx=14, pady=8)
        self.service = ttk.Combobox(f, state="readonly", width=14, values=["All Services"] + [s["name"] for s in db.get_services()])
        self.area = ttk.Combobox(f, state="readonly", width=14, values=["All Areas"] + db.get_areas())
        for cb in (self.service, self.area):
            cb.current(0); cb.pack(side="left", padx=(0, 6))
            cb.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        self.list = Scrollable(self); self.list.pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        for w in self.list.body.winfo_children():
            w.destroy()
        s = self.service.get(); a = self.area.get()
        clinics = db.get_clinics(self.search.get().strip(), None if s == "All Services" else s,
                                 None if a == "All Areas" else a)
        if not clinics:
            tk.Label(self.list.body, text="No clinics found", bg=BG, fg=MUTED).pack(pady=30)
        for c in clinics:
            ClinicRow(self.list.body, self.app, c, show_services=True).pack(fill="x", padx=14, pady=4)
