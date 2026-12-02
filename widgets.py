"""Reusable styled CRUD screen (search, sort, add/edit/delete, CSV export) and form dialog."""
import csv, re, tkinter as tk
from datetime import date, datetime
from tkinter import ttk, messagebox, filedialog
import database as db
from theme import C, FONT


class FormDialog(tk.Toplevel):
    def __init__(self, parent, title, fields, record=None):
        super().__init__(parent)
        self.title(title); self.resizable(False, False); self.transient(parent.winfo_toplevel()); self.configure(bg="white")
        self.fields, self.result, self.vars, self.refs = fields, None, {}, {}
        tk.Label(self, text=title, bg=C["accent"], fg="white", font=(FONT, 13, "bold"), anchor="w",
                 padx=20, pady=12).pack(fill="x")
        body = ttk.Frame(self, style="Card.TFrame", padding=(24, 16)); body.pack()
        for r, (col, label, kind, opts, req) in enumerate(fields):
            ttk.Label(body, text=label + (" *" if req else ""), style="Card.TLabel").grid(row=r, column=0, sticky="w", pady=7)
            val = record[col] if record and record[col] is not None else ""
            var = tk.StringVar(value=str(val))
            if kind == "ref":
                self.refs[col] = dict((lbl, i) for i, lbl in opts())
                var.set({i: lbl for lbl, i in self.refs[col].items()}.get(val, ""))
                w = ttk.Combobox(body, textvariable=var, values=list(self.refs[col]), state="readonly", width=32)
            elif kind == "combo":
                w = ttk.Combobox(body, textvariable=var, values=opts, state="readonly", width=32)
                if not val: var.set(opts[0])
            else:
                if kind == "date" and not val: var.set(date.today().isoformat())
                w = ttk.Entry(body, textvariable=var, width=35)
            w.grid(row=r, column=1, padx=(14, 0)); self.vars[col] = var
        btns = ttk.Frame(body, style="Card.TFrame"); btns.grid(row=len(fields), columnspan=2, pady=(16, 0), sticky="e")
        ttk.Button(btns, text="Cancel", style="Soft.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(btns, text="Save", style="Accent.TButton", command=self.save).pack(side="right")
        self.bind("<Return>", lambda e: self.save()); self.bind("<Escape>", lambda e: self.destroy())
        self.update_idletasks(); top = parent.winfo_toplevel()
        self.geometry(f"+{top.winfo_rootx() + (top.winfo_width() - self.winfo_width()) // 2}"
                      f"+{top.winfo_rooty() + (top.winfo_height() - self.winfo_height()) // 3}")
        self.grab_set(); self.wait_window()

    def save(self):
        data = {}
        for col, label, kind, opts, req in self.fields:
            v = self.vars[col].get().strip()
            if req and not v:
                return messagebox.showwarning("Missing data", f"{label} is required.", parent=self)
            if v and kind == "email" and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v):
                return messagebox.showwarning("Invalid", "Enter a valid email address.", parent=self)
            if v and kind == "date":
                try: datetime.strptime(v, "%Y-%m-%d")
                except ValueError:
                    return messagebox.showwarning("Invalid", f"{label} must be YYYY-MM-DD.", parent=self)
            if kind in ("int", "number"):
                try: v = (int(v) if kind == "int" else float(v or 0)) if v or kind == "number" else None
                except ValueError:
                    return messagebox.showwarning("Invalid", f"{label} must be a number.", parent=self)
            if kind == "ref": v = self.refs[col].get(v)
            data[col] = v if v != "" else None
        self.result = data
        self.destroy()


class CrudFrame(ttk.Frame):
    def __init__(self, parent, cfg):
        super().__init__(parent)
        self.cfg, self.rows, self.sort_rev = cfg, [], False
        card = ttk.Frame(self, style="Card.TFrame"); card.pack(fill="both", expand=True)
        bar = ttk.Frame(card, style="Card.TFrame"); bar.pack(fill="x", padx=18, pady=14)
        ttk.Label(bar, text="🔍", style="Card.TLabel").pack(side="left")
        self.q = tk.StringVar(); self.q.trace_add("write", lambda *a: self.refresh())
        ttk.Entry(bar, textvariable=self.q, width=34).pack(side="left", padx=8)
        self.count = ttk.Label(bar, text="", style="Card.TLabel", foreground=C["muted"]); self.count.pack(side="left", padx=10)
        for text, style, cmd in (("⭳ Export CSV", "Soft", self.export), ("🗑 Delete", "Danger", self.delete),
                                 ("✎ Edit", "Soft", self.edit), ("＋ Add New", "Accent", self.add)):
            ttk.Button(bar, text=text, style=f"{style}.TButton", command=cmd).pack(side="right", padx=4)
        keys = [c[0] for c in cfg["columns"]]
        wrap = ttk.Frame(card, style="Card.TFrame"); wrap.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        self.tree = ttk.Treeview(wrap, columns=keys, show="headings", selectmode="browse")
        for k, h, w in cfg["columns"]:
            self.tree.heading(k, text=h, command=lambda k=k: self.sort(k))
            self.tree.column(k, width=w, minwidth=50, stretch=True)
        self.tree.tag_configure("odd", background=C["zebra"])
        sb = ttk.Scrollbar(wrap, command=self.tree.yview); self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self.edit())
        self.refresh()

    def _stripe(self):
        for n, i in enumerate(self.tree.get_children()): self.tree.item(i, tags=("odd",) if n % 2 else ())

    def refresh(self):
        self.rows = db.query(self.cfg["sql"]); term = self.q.get().lower()
        self.tree.delete(*self.tree.get_children())
        keys = [c[0] for c in self.cfg["columns"]]
        for r in self.rows:
            vals = ["" if r[k] is None else r[k] for k in keys]
            if term in " ".join(map(str, vals)).lower():
                self.tree.insert("", "end", iid=str(r["id"]), values=vals)
        self._stripe(); self.count.config(text=f"{len(self.tree.get_children())} records")

    def sort(self, key):
        items = [(self.tree.set(i, key), i) for i in self.tree.get_children()]
        try: items.sort(key=lambda t: float(t[0]), reverse=self.sort_rev)
        except ValueError: items.sort(key=lambda t: t[0].lower(), reverse=self.sort_rev)
        for idx, (_, i) in enumerate(items): self.tree.move(i, "", idx)
        self.sort_rev = not self.sort_rev; self._stripe()

    def _selected(self):
        sel = self.tree.selection()
        if not sel: messagebox.showinfo("Select a record", "Please select a row first.")
        return int(sel[0]) if sel else None

    def add(self):
        d = FormDialog(self, "Add New Record", self.cfg["fields"])
        if d.result:
            db.execute(f"INSERT INTO {self.cfg['table']}({','.join(d.result)}) VALUES({','.join('?' * len(d.result))})",
                       tuple(d.result.values()))
            self.refresh()

    def edit(self):
        rid = self._selected()
        if rid is None: return
        rec = db.query(f"SELECT * FROM {self.cfg['table']} WHERE id=?", (rid,))[0]
        d = FormDialog(self, "Edit Record", self.cfg["fields"], rec)
        if d.result:
            db.execute(f"UPDATE {self.cfg['table']} SET {','.join(f'{c}=?' for c in d.result)} WHERE id=?",
                       (*d.result.values(), rid))
            self.refresh()

    def delete(self):
        rid = self._selected()
        if rid is not None and messagebox.askyesno("Confirm", "Delete this record permanently?"):
            db.execute(f"DELETE FROM {self.cfg['table']} WHERE id=?", (rid,)); self.refresh()

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow([c[1] for c in self.cfg["columns"]])
                for i in self.tree.get_children(): w.writerow(self.tree.item(i)["values"])
            messagebox.showinfo("Exported", f"Saved to {path}")
