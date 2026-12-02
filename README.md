# MediCare - Hospital CRM (Tkinter + SQLite)
Run: `python main.py` - login `admin` / `admin123` (Python 3.8+, no extra packages).
Opens maximised. F11 = true fullscreen, Esc = leave fullscreen.

Sidebar pages: Dashboard, Patients, Doctors, Appointments, Medical Records, Billing.
Demo data (12 patients, 6 doctors, appointments, records, bills) is loaded on first run.
To reset: delete `crm.db` and restart.

Files: main.py (login + app shell) - theme.py (colours/styles) - dashboard.py - widgets.py (generic CRUD UI)
config.py (entities) - database.py (schema/auth) - seed.py (demo data)

Educational project - real patient data needs encryption, audit logs and role-based access.
