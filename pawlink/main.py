"""PawLink - run:  python main.py
Demo accounts:  nada@met.edu.eg / 1234   (user)   |   admin@pawlink.com / admin123  (admin)
"""
import tkinter as tk
import database as db
from ui import BG, init_style
from pages.splash import SplashPage
from pages.login import LoginPage
from pages.home import HomePage
from pages.clinics import ClinicsPage
from pages.clinic_details import ClinicDetailsPage
from pages.adoption import AdoptionPage
from pages.pet_details import PetDetailsPage
from pages.add_pet import AddPetPage
from pages.profile import ProfilePage, PetListPage
from pages.settings import SettingsPage
from pages.admin import (AdminPage, AdminClinicsPage, AdminFormPage, AdminLocationsPage,
                         AdminServicesPage, AdminListingsPage)

PAGES = {
    "splash": SplashPage, "login": LoginPage, "home": HomePage, "clinics": ClinicsPage,
    "clinic_details": ClinicDetailsPage, "adoption": AdoptionPage, "pet_details": PetDetailsPage,
    "add_pet": AddPetPage, "profile": ProfilePage, "pet_list": PetListPage,
    "settings": SettingsPage,
    "admin": AdminPage, "admin_clinics": AdminClinicsPage, "admin_form": AdminFormPage,
    "admin_locations": AdminLocationsPage, "admin_services": AdminServicesPage,
    "admin_listings": AdminListingsPage,
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PawLink")
        self.geometry("380x680")
        self.resizable(False, False)
        self.configure(bg=BG)
        init_style(self)
        self.user = None          # logged-in user (dict) or None (visitor)
        self.current = None
        self.show("splash")

    def show(self, name, **kwargs):
        if self.current is not None:
            self.current.destroy()
        self.current = PAGES[name](self, self, **kwargs)
        self.current.pack(fill="both", expand=True)

    def require_login(self, then):
        """Visitors can browse; adding pets / favorites needs an account."""
        if self.user:
            return self.show(then) if then else None
        from tkinter import messagebox
        messagebox.showinfo("PawLink", "Please login first.")
        self.show("login")


if __name__ == "__main__":
    db.init_db()
    App().mainloop()
