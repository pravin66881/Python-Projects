"""Dashboard: colourful KPI cards, appointment-status chart and upcoming appointments."""
import tkinter as tk
from tkinter import ttk
import database as db
from theme import C, FONT

STATUSES = ["Scheduled", "Completed", "Cancelled"]
COLORS = ["#3b82f6", "#10b981", "#ef4444"]
TODAY = "date('now','localtime')"


class Dashboard(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.cards = ttk.Frame(self); self.cards.pack(fill="x")
        lower = ttk.Frame(self); lower.pack(fill="both", expand=True, pady=(16, 0))
        lower.columnconfigure(0, weight=3, uniform="a"); lower.columnconfigure(1, weight=4, uniform="a"); lower.rowconfigure(0, weight=1)
        left = tk.Frame(lower, bg="white"); left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(left, text="Appointments by status", bg="white", font=(FONT, 12, "bold")).pack(anchor="w", padx=18, pady=(14, 0))
        self.canvas = tk.Canvas(left, bg="white", highlightthickness=0); self.canvas.pack(fill="both", expand=True, padx=10, pady=10)
        self.canvas.bind("<Configure>", lambda e: self.draw_chart())
        right = tk.Frame(lower, bg="white"); right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(right, text="Upcoming appointments", bg="white", font=(FONT, 12, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
        cols = [("date", "Date", 90), ("time", "Time", 60), ("patient", "Patient", 150), ("doctor", "Doctor", 150), ("reason", "Reason", 170)]
        self.tree = ttk.Treeview(right, columns=[c[0] for c in cols], show="headings", selectmode="none")
        for k, h, w in cols: self.tree.heading(k, text=h); self.tree.column(k, width=w, stretch=True)
        self.tree.tag_configure("odd", background=C["zebra"])
        self.tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def refresh(self):
        one = lambda s: db.query(s)[0][0] or 0
        money = lambda s: "₹" + format(one(s), ",.0f")
        stats = [("🧑", "Patients", one("SELECT COUNT(*) FROM patients"), "#0ea5a4"),
                 ("🩺", "Doctors", one("SELECT COUNT(*) FROM doctors"), "#3b82f6"),
                 ("📅", "Today's appointments", one(f"SELECT COUNT(*) FROM appointments WHERE date={TODAY} AND status='Scheduled'"), "#8b5cf6"),
                 ("🔔", "Follow-ups due", one(f"SELECT COUNT(*) FROM records WHERE follow_up<={TODAY} AND follow_up!=''"), "#f59e0b"),
                 ("⏳", "Pending bills", money("SELECT SUM(amount) FROM billing WHERE status='Pending'"), "#ef4444"),
                 ("💰", "Collected", money("SELECT SUM(amount) FROM billing WHERE status='Paid'"), "#10b981")]
        for w in self.cards.winfo_children(): w.destroy()
        for i, (icon, label, val, col) in enumerate(stats):
            self.cards.columnconfigure(i, weight=1, uniform="c")
            card = tk.Frame(self.cards, bg="white"); card.grid(row=0, column=i, sticky="nsew", padx=6 if 0 < i < 5 else (0, 6) if i == 0 else (6, 0))
            tk.Frame(card, bg=col, height=5).pack(fill="x")
            tk.Label(card, text=icon, bg="white", font=(FONT, 20)).pack(pady=(12, 0))
            tk.Label(card, text=str(val), bg="white", fg=col, font=(FONT, 22, "bold")).pack()
            tk.Label(card, text=label, bg="white", fg=C["muted"]).pack(pady=(0, 14))
        self.counts = {r["status"]: r["n"] for r in db.query("SELECT status,COUNT(*) n FROM appointments GROUP BY status")}
        self.draw_chart()
        self.tree.delete(*self.tree.get_children())
        rows = db.query(f"""SELECT a.date,a.time,p.name patient,d.name doctor,a.reason FROM appointments a
            LEFT JOIN patients p ON p.id=a.patient_id LEFT JOIN doctors d ON d.id=a.doctor_id
            WHERE a.status='Scheduled' AND a.date>={TODAY} ORDER BY a.date,a.time LIMIT 12""")
        for n, r in enumerate(rows):
            self.tree.insert("", "end", values=[r[k] or "" for k in ("date", "time", "patient", "doctor", "reason")], tags=("odd",) if n % 2 else ())

    def draw_chart(self):
        c = self.canvas; c.delete("all"); counts = getattr(self, "counts", {})
        w, h = c.winfo_width(), c.winfo_height()
        if w < 50: return
        top = max(max(counts.values(), default=1), 1); base, ceil_ = h - 36, 30; slot = (w - 40) / len(STATUSES)
        for k in range(5):
            y = base - (base - ceil_) * k / 4; c.create_line(30, y, w - 10, y, fill="#eef2f7")
            c.create_text(22, y, text=str(round(top * k / 4)), fill=C["muted"], font=(FONT, 8), anchor="e")
        for i, s in enumerate(STATUSES):
            n = counts.get(s, 0); bh = (base - ceil_) * n / top; x = 40 + i * slot + slot * 0.2
            c.create_rectangle(x, base - bh, x + slot * 0.6, base, fill=COLORS[i], outline="")
            c.create_text(x + slot * 0.3, base - bh - 12, text=str(n), font=(FONT, 12, "bold"), fill=COLORS[i])
            c.create_text(x + slot * 0.3, base + 16, text=s, fill=C["text"], font=(FONT, 10))
