import tkinter as tk
from ui import *


class SplashPage(Page):
    """Screen 1: Splash / Get Started / Login"""

    def build(self, **kw):
        tk.Label(self, image=load_image("logo.png", (110, 92)), bg=BG).pack(pady=(40, 0))
        tk.Label(self, text="PawLink", font=("Segoe UI", 30, "bold"), fg=PRIMARY, bg=BG).pack()
        tk.Label(self, text="Healthy Pets  •  Happier Lives", font=F_BODY, fg=MUTED, bg=BG).pack()
        tk.Label(self, text="Find the right vet clinic\nor give a pet a second chance",
                 font=("Segoe UI", 11), fg=TEXT, bg=BG).pack(pady=24)
        button(self, "Get Started", lambda: self.app.show("home")).pack(fill="x", padx=40)
        button(self, "Login", lambda: self.app.show("login"), outline=True).pack(fill="x", padx=40, pady=10)
        tk.Label(self, image=load_image("splash_illustration.png", (300, 150)), bg=BG).pack(side="bottom")
