"""Database layer: SQLite connection, schema, helpers, authentication."""
import sqlite3, hashlib, secrets
from contextlib import closing

DB_FILE = "crm.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
    salt TEXT NOT NULL, password TEXT NOT NULL, role TEXT DEFAULT 'Admin');
CREATE TABLE IF NOT EXISTS patients(id INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER,
    gender TEXT, blood_group TEXT, phone TEXT, email TEXT, address TEXT, registered TEXT DEFAULT CURRENT_DATE);
CREATE TABLE IF NOT EXISTS doctors(id INTEGER PRIMARY KEY, name TEXT NOT NULL, specialization TEXT,
    phone TEXT, email TEXT, availability TEXT);
CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id INTEGER REFERENCES doctors(id) ON DELETE SET NULL,
    date TEXT NOT NULL, time TEXT, reason TEXT, status TEXT DEFAULT 'Scheduled');
CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id INTEGER REFERENCES doctors(id) ON DELETE SET NULL,
    date TEXT, diagnosis TEXT, prescription TEXT, follow_up TEXT);
CREATE TABLE IF NOT EXISTS billing(id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    description TEXT, amount REAL DEFAULT 0, status TEXT DEFAULT 'Pending', date TEXT DEFAULT CURRENT_DATE);
"""

def _connect():
    c = sqlite3.connect(DB_FILE)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def query(sql, args=()):
    with closing(_connect()) as c:
        return c.execute(sql, args).fetchall()

def execute(sql, args=()):
    with closing(_connect()) as c:
        cur = c.execute(sql, args)
        c.commit()
        return cur.lastrowid

def _hash(pw, salt):
    return hashlib.sha256((salt + pw).encode()).hexdigest()

def init_db():
    with closing(_connect()) as c:
        c.executescript(SCHEMA)
        c.commit()
    if not query("SELECT 1 FROM users"):
        create_user("admin", "admin123")

def create_user(username, pw, role="Admin"):
    salt = secrets.token_hex(8)
    execute("INSERT INTO users(username,salt,password,role) VALUES(?,?,?,?)",
            (username, salt, _hash(pw, salt), role))

def authenticate(username, pw):
    rows = query("SELECT * FROM users WHERE username=?", (username,))
    return bool(rows) and rows[0]["password"] == _hash(pw, rows[0]["salt"])
