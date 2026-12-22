import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os, shutil, uuid
import database as db
from ui import *


class AddPetPage(Page):
    """Screen 7: Add a Pet for Adoption (Sequence: Add Adoption Listing - validate -> save -> confirm)"""

    def build(self, **kw):
        self.image_path = None
        self.header("Add a Pet for Adoption", back="adoption")
        sc = Scrollable(self); sc.pack(fill="both", expand=True)
        f = sc.body

        def label(t):
            tk.Label(f, text=t, bg=BG, fg=TEXT, font=F_SMALL).pack(anchor="w", padx=16, pady=(8, 0))

        label("Pet Name*");        self.name = entry(f);  self.name.pack(fill="x", padx=16, ipady=6)
        label("Type*");            self.type = ttk.Combobox(f, state="readonly", values=["Cat", "Dog", "Other"]); self.type.pack(fill="x", padx=16)
        label("Age* (e.g. 2 years / 6 months)"); self.age = entry(f); self.age.pack(fill="x", padx=16, ipady=6)
        label("Gender*");          self.gender = ttk.Combobox(f, state="readonly", values=["Male", "Female"]); self.gender.pack(fill="x", padx=16)
        label("Description*");     self.desc = tk.Text(f, height=4, font=F_BODY, relief="solid", bd=1); self.desc.pack(fill="x", padx=16)
        label("Location*");        self.loc = ttk.Combobox(f, state="readonly", values=db.get_locations()); self.loc.pack(fill="x", padx=16)
        label("Image (jpg, png)")
        r = tk.Frame(f, bg=BG); r.pack(fill="x", padx=16)
        tk.Button(r, text="🖼 Choose Image", command=self.choose, bg=WHITE, relief="solid", bd=1,
                  cursor="hand2", font=F_BODY).pack(side="left")
        self.img_lbl = tk.Label(r, text="no file", bg=BG, fg=MUTED, font=F_SMALL); self.img_lbl.pack(side="left", padx=8)
        button(f, "Add Pet", self.save).pack(fill="x", padx=16, pady=16)

    def choose(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")])
        if p:
            self.image_path = p
            self.img_lbl.config(text=os.path.basename(p))

    def save(self):
        name, typ, gender = self.name.get().strip(), self.type.get(), self.gender.get()
        desc, loc = self.desc.get("1.0", "end").strip(), self.loc.get().strip()
        age = db.parse_age(self.age.get())
        if not (name and typ and gender and desc and loc):
            return messagebox.showwarning("PawLink", "Please fill all required (*) fields.")
        if age is None:
            return messagebox.showwarning("PawLink", "Age must look like: 2 years  or  6 months")
        img = None
        if self.image_path:                       # copy chosen image into assets/images
            img = f"user_{uuid.uuid4().hex[:8]}{os.path.splitext(self.image_path)[1]}"
            shutil.copy(self.image_path, os.path.join(IMG_DIR, img))
        try:
            db.add_listing(name, typ, age, gender, desc, loc, img, self.app.user["id"],
                           self.app.user["name"])
        except ValueError as e:
            return messagebox.showerror("PawLink", str(e))
        messagebox.showinfo("PawLink", f"{name} was added for adoption!")
        self.app.show("adoption")
