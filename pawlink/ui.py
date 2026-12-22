"""Shared theme + reusable widgets for PawLink (Tkinter)."""
import os
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")

PRIMARY = "#1D6B5C"
PRIMARY_DARK = "#14554A"
BG = "#FBF8EE"
WHITE = "#FFFFFF"
TEXT = "#1F2D2A"
MUTED = "#7A8580"
CHIP_BG = "#EEF1EC"
BORDER = "#DDE3DC"
RED = "#E0524D"
STAR = "#F5B301"

F_TITLE = ("Segoe UI", 20, "bold")
F_H1 = ("Segoe UI", 15, "bold")
F_H2 = ("Segoe UI", 12, "bold")
F_BODY = ("Segoe UI", 10)
F_SMALL = ("Segoe UI", 9)

_cache = {}


def load_image(name, size=None):
    """Load assets/images/<name> (resized to (w, h) if given). Returns None if missing."""
    key = (name, size)
    if key in _cache:
        return _cache[key]
    path = os.path.join(IMG_DIR, name) if name else ""
    if not name or not os.path.exists(path):
        _cache[key] = None
        return None
    img = Image.open(path).convert("RGB")
    if size:
        img = img.resize(size, Image.LANCZOS)
    _cache[key] = ImageTk.PhotoImage(img)
    return _cache[key]


def user_image(path, size):
    """Image chosen by the user in 'Add Pet' (absolute path) or bundled image name."""
    key = ("user", path, size)
    if key in _cache:
        return _cache[key]
    full = path if path and os.path.isabs(path) else os.path.join(IMG_DIR, path or "")
    if not path or not os.path.exists(full):
        return None
    _cache[key] = ImageTk.PhotoImage(Image.open(full).convert("RGB").resize(size, Image.LANCZOS))
    return _cache[key]


def init_style(root):
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure("TCombobox", fieldbackground=WHITE, background=WHITE, bordercolor=BORDER, padding=6)
    root.option_add("*TCombobox*Listbox.font", F_BODY)


def button(parent, text, command, outline=False, **kw):
    if outline:
        b = tk.Button(parent, text=text, command=command, bg=BG, fg=PRIMARY, font=F_H2, relief="solid",
                      bd=1, highlightthickness=0, activebackground=CHIP_BG, cursor="hand2", pady=7, **kw)
    else:
        b = tk.Button(parent, text=text, command=command, bg=PRIMARY, fg=WHITE, font=F_H2, relief="flat",
                      activebackground=PRIMARY_DARK, activeforeground=WHITE, cursor="hand2", pady=8, **kw)
    return b


def entry(parent, placeholder="", show=None):
    e = tk.Entry(parent, font=F_BODY, relief="solid", bd=1, highlightthickness=0, bg=WHITE, fg=TEXT, show=show)
    e.configure(highlightbackground=BORDER)
    return e


def chip(parent, text):
    return tk.Label(parent, text=text, bg=CHIP_BG, fg=PRIMARY, font=F_SMALL, padx=7, pady=2)


class Page(tk.Frame):
    """Base page; `app` is the main controller (app.show('name'), app.user)."""
    nav_active = None  # 'home' | 'clinics' | 'adoption' | 'profile' | None

    def __init__(self, parent, app, **kw):
        super().__init__(parent, bg=BG)
        self.app = app
        self.build(**kw)
        if self.nav_active:
            self.bottom_nav()

    def build(self, **kw):
        raise NotImplementedError

    # ---- shared pieces
    def header(self, title, back=None, right=None):
        h = tk.Frame(self, bg=BG)
        h.pack(fill="x", padx=14, pady=(12, 6))
        if back:
            tk.Button(h, text="←", font=("Segoe UI", 16), bg=BG, fg=PRIMARY, relief="flat", bd=0,
                      cursor="hand2", command=lambda: self.app.show(back)).pack(side="left")
        tk.Label(h, text=title, font=F_H1, bg=BG, fg=PRIMARY).pack(side="left", padx=8)
        if right:
            right(h)
        return h

    def bottom_nav(self):
        nav = tk.Frame(self, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        nav.pack(side="bottom", fill="x")
        for key, icon, label in [("home", "🏠", "Home"), ("clinics", "🩺", "Clinics"),
                                 ("adoption", "🐾", "Adoption"), ("profile", "👤", "Profile")]:
            active = key == self.nav_active
            f = tk.Frame(nav, bg=WHITE, cursor="hand2")
            f.pack(side="left", expand=True, fill="x", pady=4)
            col = PRIMARY if active else MUTED
            a = tk.Label(f, text=icon, bg=WHITE, fg=col, font=("Segoe UI Emoji", 14))
            b = tk.Label(f, text=label, bg=WHITE, fg=col, font=("Segoe UI", 8, "bold" if active else "normal"))
            a.pack(); b.pack()
            for w in (f, a, b):
                w.bind("<Button-1>", lambda e, k=key: self.app.show(k))


class Scrollable(tk.Frame):
    """Vertical scrolling area. Put widgets in `.body`."""

    def __init__(self, parent, bg=BG):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.body = tk.Frame(self.canvas, bg=bg)
        self.body.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self._win = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self._win, width=e.width))
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>", self._wheel)

    def _wheel(self, e):
        try:
            self.canvas.yview_scroll(int(-e.delta / 120), "units")
        except tk.TclError:
            pass


def card(parent, on_click=None):
    c = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
    if on_click:
        c.configure(cursor="hand2")
    return c


def bind_click(widget, command):
    """Bind click on widget and all its children."""
    widget.bind("<Button-1>", lambda e: command())
    for ch in widget.winfo_children():
        bind_click(ch, command)
