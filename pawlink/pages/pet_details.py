import tkinter as tk
from tkinter import messagebox
import database as db
from ui import *


class PetDetailsPage(Page):
    """Screen 6: Pet details (Use case: View Pet Details) + favorite + Contact the Owner"""

    def build(self, pet_id=None, **kw):
        p = db.get_listing(pet_id)
        if not p:
            return tk.Label(self, text="Pet not found").pack()
        top = tk.Frame(self, bg=BG); top.pack(fill="x", padx=14, pady=(10, 4))
        tk.Button(top, text="←", font=("Segoe UI", 16), bg=BG, fg=PRIMARY, relief="flat", bd=0, cursor="hand2",
                  command=lambda: self.app.show("adoption")).pack(side="left")
        self.heart = tk.Button(top, font=("Segoe UI", 16), bg=BG, relief="flat", bd=0, cursor="hand2",
                               command=lambda: self.fav(p["id"]))
        self.heart.pack(side="right")
        self.paint_heart(p["id"])

        tk.Label(self, image=user_image(p["image_path"], (330, 140)), bg=BG).pack()
        b = tk.Frame(self, bg=BG); b.pack(fill="x", padx=18, pady=8)
        tk.Label(b, text=p["name"], font=F_H1, bg=BG, fg=PRIMARY).pack(anchor="w")
        tk.Label(b, text=f"{p['type']} • {db.age_text(p['age'])} • {p['gender']}", bg=BG, fg=MUTED, font=F_BODY).pack(anchor="w")
        tk.Label(b, text=f"📍 {p['location']}", bg=BG, fg=MUTED, font=F_BODY).pack(anchor="w")
        tk.Label(b, text=f"About {p['name']}", font=F_H2, bg=BG, fg=TEXT).pack(anchor="w", pady=(10, 2))
        tk.Label(b, text=p["description"], bg=BG, fg=TEXT, font=F_BODY, wraplength=320, justify="left").pack(anchor="w")
        grid = tk.Frame(b, bg=BG); grid.pack(fill="x", pady=10)
        for i, (k, v) in enumerate([("Age", db.age_text(p["age"])), ("Type", p["type"]),
                                    ("Gender", p["gender"]), ("Location", p["location"])]):
            tk.Label(grid, text=k, bg=BG, fg=MUTED, font=F_BODY).grid(row=i, column=0, sticky="w", pady=3)
            tk.Label(grid, text=v, bg=BG, fg=TEXT, font=F_BODY).grid(row=i, column=1, sticky="e", padx=40)
            grid.columnconfigure(1, weight=1)
        u = self.app.user
        if u and (p["user_id"] == u["id"] or u["role"] == "admin"):
            tk.Button(self, text="🗑  Delete this listing", fg=RED, bg=BG, relief="flat", cursor="hand2",
                      command=lambda: self.delete(p)).pack(side="bottom")
        button(self, "✉  Contact the Owner", lambda: messagebox.showinfo(
            "Contact the Owner", f"{p['contact_name'] or 'Owner'}\n📞 {p['contact_phone'] or '-'}")
        ).pack(side="bottom", fill="x", padx=18, pady=12)

    def delete(self, p):
        if messagebox.askyesno("Delete", f"Delete {p['name']}?"):
            try:
                db.delete_listing(self.app.user, p["id"])
            except (PermissionError, ValueError) as e:
                return messagebox.showerror("PawLink", str(e))
            self.app.show("adoption")

    def paint_heart(self, listing_id):
        fav = self.app.user and db.is_favorite(self.app.user["id"], listing_id)
        self.heart.configure(text="♥" if fav else "♡", fg=RED if fav else MUTED)

    def fav(self, listing_id):
        if not self.app.user:
            return self.app.require_login(None)
        db.toggle_favorite(self.app.user["id"], listing_id)
        self.paint_heart(listing_id)
