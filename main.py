"""MediCare Hospital CRM - entry point.  Run: python main.py   (login: admin / admin123)"""
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
import database as db
from config import ENTITIES
from dashboard import Dashboard
from seed import seed
from theme import C, FONT, apply, go_fullscreen
from widgets import CrudFrame

ICONS = {"Dashboard": "📊", "Patients": "🧑", "Doctors": "🩺", "Appointments": "📅", "Medical Records": "📋", "Billing": "💳"}


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MediCare CRM - Login"); apply(self); self.configure(bg=C["side"]); go_fullscreen(self)
        self.success = False
        left = tk.Frame(self, bg=C["side"]); left.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(left, text="🏥", bg=C["side"], font=(FONT, 54)).pack()
        tk.Label(left, text="MediCare CRM", bg=C["side"], fg="white", font=(FONT, 30, "bold")).pack()
        tk.Label(left, text="Hospital patient & appointment management", bg=C["side"], fg="#9fb6cc", font=(FONT, 12)).pack(pady=(2, 22))
        card = tk.Frame(left, bg="white", padx=40, pady=30); card.pack()
        tk.Label(card, text="Sign in", bg="white", font=(FONT, 16, "bold")).grid(columnspan=2, sticky="w", pady=(0, 14))
        self.u, self.p = tk.StringVar(value="admin"), tk.StringVar()
        for r, (lbl, var, show) in enumerate((("Username", self.u, ""), ("Password", self.p, "•")), 1):
            tk.Label(card, text=lbl, bg="white", fg=C["muted"]).grid(row=r * 2 - 1, column=0, sticky="w")
            e = ttk.Entry(card, textvariable=var, show=show, width=32); e.grid(row=r * 2, column=0, pady=(2, 12))
            if r == 2: e.focus()
        ttk.Button(card, text="Login", style="Accent.TButton", command=self.login).grid(row=5, sticky="ew", pady=(4, 0))
        tk.Label(card, text="Demo login:  admin / admin123", bg="white", fg=C["muted"], font=(FONT, 9)).grid(row=6, pady=(12, 0))
        self.bind("<Return>", lambda e: self.login())

    def login(self):
        if db.authenticate(self.u.get().strip(), self.p.get()): self.success = True; self.destroy()
        else: messagebox.showerror("Login failed", "Invalid username or password.")


class App(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.title("MediCare Hospital CRM"); apply(self); go_fullscreen(self); self.logged_out = False
        self.columnconfigure(1, weight=1); self.rowconfigure(0, weight=1)
        side = tk.Frame(self, bg=C["side"], width=240); side.grid(row=0, column=0, sticky="ns"); side.grid_propagate(False)
        tk.Label(side, text="🏥  MediCare", bg=C["side"], fg="white", font=(FONT, 18, "bold"), pady=22).pack(fill="x")
        main = ttk.Frame(self); main.grid(row=0, column=1, sticky="nsew")
        main.rowconfigure(1, weight=1); main.columnconfigure(0, weight=1)
        top = tk.Frame(main, bg="white", height=64); top.grid(row=0, column=0, sticky="ew"); top.pack_propagate(False)
        self.title_lbl = tk.Label(top, text="", bg="white", font=(FONT, 17, "bold"), fg=C["text"]); self.title_lbl.pack(side="left", padx=26)
        tk.Label(top, text=f"👤 {user}", bg="white", fg=C["text"], font=(FONT, 10, "bold")).pack(side="right", padx=26)
        self.clock = tk.Label(top, bg="white", fg=C["muted"]); self.clock.pack(side="right", padx=10)
        body = ttk.Frame(main, padding=24); body.grid(row=1, column=0, sticky="nsew")
        body.rowconfigure(0, weight=1); body.columnconfigure(0, weight=1)
        self.pages = {"Dashboard": Dashboard(body)}
        for name, cfg in ENTITIES.items(): self.pages[name] = CrudFrame(body, cfg)
        self.nav = {}
        for name in self.pages:
            b = tk.Label(side, text=f"  {ICONS[name]}   {name}", bg=C["side"], fg="#cfe0ef", anchor="w", font=(FONT, 12), padx=14, pady=12, cursor="hand2")
            b.pack(fill="x"); b.bind("<Button-1>", lambda e, n=name: self.show(n))
            b.bind("<Enter>", lambda e, b=b: b["bg"] != C["accent"] and b.config(bg=C["side_hi"]))
            b.bind("<Leave>", lambda e, b=b: b["bg"] != C["accent"] and b.config(bg=C["side"]))
            self.nav[name] = b; self.pages[name].grid(row=0, column=0, sticky="nsew")
        out = tk.Label(side, text="  ⎋   Logout", bg=C["side"], fg="#ffb4b4", anchor="w", font=(FONT, 12), padx=14, pady=12, cursor="hand2")
        out.pack(side="bottom", fill="x"); out.bind("<Button-1>", lambda e: self.logout())
        tk.Label(side, text="F11 fullscreen · Esc exit", bg=C["side"], fg="#6f8aa6", font=(FONT, 9)).pack(side="bottom", pady=4)
        self.show("Dashboard"); self.tick()

    def show(self, name):
        for n, b in self.nav.items(): b.config(bg=C["accent"] if n == name else C["side"], fg="white" if n == name else "#cfe0ef")
        self.pages[name].tkraise(); self.pages[name].refresh(); self.title_lbl.config(text=name)

    def tick(self):
        self.clock.config(text=datetime.now().strftime("%a, %d %b %Y   %I:%M:%S %p")); self.after(1000, self.tick)

    def logout(self):
        self.logged_out = True; self.destroy()


if __name__ == "__main__":
    db.init_db(); seed()
    while True:
        login = LoginWindow(); login.mainloop()
        if not login.success: break
        app = App(login.u.get()); app.mainloop()
        if not app.logged_out: break
