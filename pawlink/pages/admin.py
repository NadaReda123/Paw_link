import tkinter as tk
from tkinter import messagebox
import database as db
from ui import *


class AdminPage(Page):
    """Admin dashboard - Manage Clinics (CRUD). Sequence: Admin Login & Manage Clinic."""

    def build(self, **kw):
        def logout(h):
            tk.Button(h, text="Log out", bg=BG, fg=RED, relief="flat", cursor="hand2",
                      command=lambda: (setattr(self.app, "user", None), self.app.show("splash"))).pack(side="right")
        self.header("Admin - Clinics", right=logout)
        button(self, "＋ Add Clinic", lambda: self.app.show("admin_form")).pack(fill="x", padx=14, pady=4)
        sc = Scrollable(self); sc.pack(fill="both", expand=True)
        for c in db.get_clinics():
            r = card(sc.body); r.pack(fill="x", padx=14, pady=4)
            tk.Label(r, text=c["name"], font=F_H2, bg=WHITE, fg=TEXT).pack(anchor="w", padx=8, pady=(6, 0))
            tk.Label(r, text=c["address"], font=F_SMALL, bg=WHITE, fg=MUTED).pack(anchor="w", padx=8)
            b = tk.Frame(r, bg=WHITE); b.pack(anchor="e", padx=6, pady=4)
            tk.Button(b, text="Edit", fg=PRIMARY, bg=WHITE, relief="flat", cursor="hand2",
                      command=lambda i=c["id"]: self.app.show("admin_form", clinic_id=i)).pack(side="left")
            tk.Button(b, text="Delete", fg=RED, bg=WHITE, relief="flat", cursor="hand2",
                      command=lambda i=c["id"], n=c["name"]: self.delete(i, n)).pack(side="left")

    def delete(self, cid, name):
        if messagebox.askyesno("Delete", f"Delete {name}?"):
            db.delete_clinic(cid)
            messagebox.showinfo("PawLink", "Clinic deleted.")
            self.app.show("admin")


class AdminFormPage(Page):
    def build(self, clinic_id=None, **kw):
        self.cid = clinic_id
        c = db.get_clinic(clinic_id) if clinic_id else {}
        self.header("Edit Clinic" if clinic_id else "Add Clinic", back="admin")
        self.f = {}
        for key, label in [("name", "Name*"), ("address", "Area*"), ("phone", "Phone"),
                           ("working_hours", "Working hours"), ("description", "Description")]:
            tk.Label(self, text=label, bg=BG, fg=TEXT, font=F_SMALL).pack(anchor="w", padx=16, pady=(6, 0))
            e = entry(self); e.pack(fill="x", padx=16, ipady=5)
            e.insert(0, c.get(key) or ""); self.f[key] = e
        tk.Label(self, text="Services", bg=BG, fg=TEXT, font=F_SMALL).pack(anchor="w", padx=16, pady=(8, 0))
        box = tk.Frame(self, bg=BG); box.pack(anchor="w", padx=16)
        self.vars = {}
        for i, s in enumerate(db.get_services()):
            v = tk.BooleanVar(value=s["name"] in c.get("services", []))
            tk.Checkbutton(box, text=s["name"], variable=v, bg=BG, font=F_SMALL).grid(row=i // 2, column=i % 2, sticky="w")
            self.vars[s["name"]] = v
        button(self, "Save", self.save).pack(fill="x", padx=16, pady=14)

    def save(self):
        data = {k: e.get().strip() for k, e in self.f.items()}
        if not data["name"] or not data["address"]:
            return messagebox.showwarning("PawLink", "Name and area are required.")
        db.save_clinic(data, [s for s, v in self.vars.items() if v.get()], self.cid)
        messagebox.showinfo("PawLink", "Saved successfully.")
        self.app.show("admin")
