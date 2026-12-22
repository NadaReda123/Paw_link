import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import database as db
import permissions as perm
from ui import *


def _safe(action, *args, **kw):
    """Run a db action and show friendly errors (PermissionError / ValueError)."""
    try:
        return True, action(*args, **kw)
    except (PermissionError, ValueError) as e:
        messagebox.showerror("PawLink", str(e))
        return False, None


class AdminPage(Page):
    """Admin dashboard: shows the admin's permissions and links to the management screens."""

    def build(self, **kw):
        def logout(h):
            tk.Button(h, text="Log out", bg=BG, fg=RED, relief="flat", cursor="hand2",
                      command=lambda: (setattr(self.app, "user", None), self.app.show("splash"))).pack(side="right")
        self.header("Admin Panel", right=logout)
        tk.Label(self, text=f"Signed in as {self.app.user['name']}  (admin)", bg=BG, fg=MUTED, font=F_SMALL).pack(anchor="w", padx=16)

        u = self.app.user
        for text, p, target in [("🩺  Manage Clinics", "manage_clinics", "admin_clinics"),
                                ("📍  Manage Locations", "manage_locations", "admin_locations"),
                                ("🧰  Manage Services", "manage_services", "admin_services"),
                                ("🐾  Moderate Adoption Listings", "moderate_listings", "admin_listings")]:
            b = button(self, text, lambda t=target: self.app.show(t))
            if not perm.can(u, p):
                b.config(state="disabled")
            b.pack(fill="x", padx=16, pady=5)

        tk.Label(self, text="Admin permissions", font=F_H2, bg=BG, fg=PRIMARY).pack(anchor="w", padx=16, pady=(14, 2))
        for p in sorted(perm.ADMIN - perm.USER):
            tk.Label(self, text="✔  " + p.replace("_", " ").capitalize(), bg=BG, fg=TEXT, font=F_BODY).pack(anchor="w", padx=24)


class AdminClinicsPage(Page):
    def build(self, **kw):
        self.header("Manage Clinics", back="admin")
        button(self, "＋ Add Clinic", lambda: self.app.show("admin_form")).pack(fill="x", padx=14, pady=4)
        sc = Scrollable(self); sc.pack(fill="both", expand=True)
        for c in db.get_clinics():
            r = card(sc.body); r.pack(fill="x", padx=14, pady=4)
            tk.Label(r, text=c["name"], font=F_H2, bg=WHITE, fg=TEXT).pack(anchor="w", padx=8, pady=(6, 0))
            tk.Label(r, text=f"📍 {c['address']}", font=F_SMALL, bg=WHITE, fg=MUTED).pack(anchor="w", padx=8)
            b = tk.Frame(r, bg=WHITE); b.pack(anchor="e", padx=6, pady=4)
            tk.Button(b, text="Edit", fg=PRIMARY, bg=WHITE, relief="flat", cursor="hand2",
                      command=lambda i=c["id"]: self.app.show("admin_form", clinic_id=i)).pack(side="left")
            tk.Button(b, text="Delete", fg=RED, bg=WHITE, relief="flat", cursor="hand2",
                      command=lambda i=c["id"], n=c["name"]: self.delete(i, n)).pack(side="left")

    def delete(self, cid, name):
        if messagebox.askyesno("Delete", f"Delete {name}?"):
            ok, _ = _safe(db.delete_clinic, self.app.user, cid)
            if ok:
                self.app.show("admin_clinics")


class AdminFormPage(Page):
    """Add / edit a clinic - the area is chosen from the locations managed by the admin."""

    def build(self, clinic_id=None, **kw):
        self.cid = clinic_id
        c = db.get_clinic(clinic_id) if clinic_id else {}
        self.header("Edit Clinic" if clinic_id else "Add Clinic", back="admin_clinics")
        sc = Scrollable(self); sc.pack(fill="both", expand=True)
        f = sc.body
        self.f = {}
        for key, label in [("name", "Name*"), ("phone", "Phone"),
                           ("working_hours", "Working hours"), ("description", "Description")]:
            tk.Label(f, text=label, bg=BG, fg=TEXT, font=F_SMALL).pack(anchor="w", padx=16, pady=(6, 0))
            e = entry(f); e.pack(fill="x", padx=16, ipady=5)
            e.insert(0, c.get(key) or ""); self.f[key] = e
        tk.Label(f, text="Location*", bg=BG, fg=TEXT, font=F_SMALL).pack(anchor="w", padx=16, pady=(6, 0))
        self.area = ttk.Combobox(f, state="readonly", values=db.get_locations())
        self.area.pack(fill="x", padx=16)
        if c.get("address"):
            self.area.set(c["address"])
        tk.Label(f, text="Services", bg=BG, fg=TEXT, font=F_SMALL).pack(anchor="w", padx=16, pady=(8, 0))
        box = tk.Frame(f, bg=BG); box.pack(anchor="w", padx=16)
        self.vars = {}
        for i, s in enumerate(db.get_services()):
            v = tk.BooleanVar(value=s["name"] in c.get("services", []))
            tk.Checkbutton(box, text=s["name"], variable=v, bg=BG, font=F_SMALL).grid(row=i // 2, column=i % 2, sticky="w")
            self.vars[s["name"]] = v
        button(f, "Save", self.save).pack(fill="x", padx=16, pady=14)

    def save(self):
        data = {k: e.get().strip() for k, e in self.f.items()}
        data["address"] = self.area.get()
        ok, _ = _safe(db.save_clinic, self.app.user, data, [s for s, v in self.vars.items() if v.get()], self.cid)
        if ok:
            messagebox.showinfo("PawLink", "Saved successfully.")
            self.app.show("admin_clinics")


class _NameListPage(Page):
    """Small manager for a list of names (locations / services)."""
    title = ""
    placeholder = ""

    def items(self): raise NotImplementedError
    def add(self, name): raise NotImplementedError
    def delete(self, name): raise NotImplementedError
    def rename(self, old, new): return None          # optional

    def build(self, **kw):
        self.header(self.title, back="admin")
        row = tk.Frame(self, bg=BG); row.pack(fill="x", padx=14, pady=4)
        self.new = entry(row); self.new.pack(side="left", fill="x", expand=True, ipady=6)
        tk.Button(row, text="＋ Add", bg=PRIMARY, fg=WHITE, relief="flat", cursor="hand2", font=F_SMALL,
                  command=self.on_add).pack(side="left", padx=(6, 0), ipady=4)
        sc = Scrollable(self); sc.pack(fill="both", expand=True)
        for name in self.items():
            r = card(sc.body); r.pack(fill="x", padx=14, pady=3)
            tk.Label(r, text=name, bg=WHITE, fg=TEXT, font=F_BODY).pack(side="left", padx=10, pady=8)
            tk.Button(r, text="Delete", fg=RED, bg=WHITE, relief="flat", cursor="hand2",
                      command=lambda n=name: self.on_delete(n)).pack(side="right")
            if self.can_rename:
                tk.Button(r, text="Rename", fg=PRIMARY, bg=WHITE, relief="flat", cursor="hand2",
                          command=lambda n=name: self.on_rename(n)).pack(side="right")

    can_rename = False

    def reload(self):
        self.app.show(self.page_name)

    def on_add(self):
        ok, _ = _safe(self.add, self.new.get())
        if ok:
            self.reload()

    def on_delete(self, name):
        if messagebox.askyesno("Delete", f"Delete '{name}'?"):
            ok, _ = _safe(self.delete, name)
            if ok:
                self.reload()

    def on_rename(self, old):
        new = simpledialog.askstring("Rename", f"New name for '{old}':", initialvalue=old, parent=self)
        if new and new.strip() != old:
            ok, _ = _safe(self.rename, old, new)
            if ok:
                self.reload()


class AdminLocationsPage(_NameListPage):
    title, page_name, can_rename = "Manage Locations", "admin_locations", True
    def items(self): return db.get_locations()
    def add(self, name): db.add_location(self.app.user, name)
    def rename(self, old, new): db.rename_location(self.app.user, old, new)
    def delete(self, name): db.delete_location(self.app.user, name)


class AdminServicesPage(_NameListPage):
    title, page_name = "Manage Services", "admin_services"
    def items(self): return [s["name"] for s in db.get_services()]
    def add(self, name): db.add_service(self.app.user, name)
    def delete(self, name): db.delete_service(self.app.user, name)


class AdminListingsPage(Page):
    """Moderation: the admin can delete ANY adoption listing."""

    def build(self, **kw):
        self.header("Moderate Listings", back="admin")
        sc = Scrollable(self); sc.pack(fill="both", expand=True)
        rows = db.get_listings()
        if not rows:
            tk.Label(sc.body, text="No listings", bg=BG, fg=MUTED).pack(pady=30)
        for p in rows:
            r = card(sc.body); r.pack(fill="x", padx=14, pady=3)
            tk.Label(r, text=f"{p['name']} • {p['type']} • {p['location']}", bg=WHITE, fg=TEXT, font=F_BODY).pack(side="left", padx=10, pady=8)
            tk.Button(r, text="Delete", fg=RED, bg=WHITE, relief="flat", cursor="hand2",
                      command=lambda i=p["id"], n=p["name"]: self.delete(i, n)).pack(side="right")

    def delete(self, lid, name):
        if messagebox.askyesno("Delete", f"Delete listing '{name}'?"):
            ok, _ = _safe(db.delete_listing, self.app.user, lid)
            if ok:
                self.app.show("admin_listings")
