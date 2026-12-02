"""Colour palette and ttk styling for the whole application."""
from tkinter import ttk

C = dict(bg="#f1f5f9", side="#0b2540", side_hi="#17507a", accent="#0ea5a4", accent_dk="#0b8584",
         text="#1e293b", muted="#64748b", card="#ffffff", danger="#ef4444", zebra="#f1f8f8", border="#e2e8f0")
FONT = "Segoe UI"


def apply(root):
    s = ttk.Style(root); s.theme_use("clam"); root.configure(bg=C["bg"])
    s.configure(".", font=(FONT, 10), background=C["bg"], foreground=C["text"])
    s.configure("TFrame", background=C["bg"]); s.configure("Card.TFrame", background=C["card"])
    s.configure("TLabel", background=C["bg"]); s.configure("Card.TLabel", background=C["card"])
    s.configure("Treeview", rowheight=36, font=(FONT, 10), background="white", fieldbackground="white", borderwidth=0)
    s.configure("Treeview.Heading", font=(FONT, 10, "bold"), background=C["side"], foreground="white",
                padding=9, relief="flat")
    s.map("Treeview.Heading", background=[("active", C["side_hi"])])
    s.map("Treeview", background=[("selected", C["accent"])], foreground=[("selected", "white")])
    for name, col, dark, fg in (("Accent", C["accent"], C["accent_dk"], "white"),
                                ("Danger", C["danger"], "#c53030", "white"),
                                ("Soft", "#dbe4ee", "#c3d0de", C["text"])):
        s.configure(f"{name}.TButton", background=col, foreground=fg, padding=(16, 8), borderwidth=0,
                    font=(FONT, 10, "bold"), focuscolor=col)
        s.map(f"{name}.TButton", background=[("active", dark)])
    s.configure("TEntry", padding=7, fieldbackground="white"); s.configure("TCombobox", padding=6)
    s.configure("Vertical.TScrollbar", background="#cbd5e1", troughcolor=C["bg"], borderwidth=0)


def go_fullscreen(win):
    """Maximise on Windows/macOS/Linux; F11 toggles true fullscreen, Esc leaves it."""
    try: win.state("zoomed")
    except Exception:
        try: win.attributes("-zoomed", True)
        except Exception: win.geometry(f"{win.winfo_screenwidth()}x{win.winfo_screenheight()}+0+0")
    win.bind("<F11>", lambda e: win.attributes("-fullscreen", not win.attributes("-fullscreen")))
    win.bind("<Escape>", lambda e: win.attributes("-fullscreen", False))
