"""Demo data, inserted once when the database is empty."""
from datetime import date, timedelta
import database as db


def d(offset): return (date.today() + timedelta(days=offset)).isoformat()


def seed():
    if db.query("SELECT 1 FROM patients LIMIT 1"): return
    patients = [
        ("Aarav Nair", 34, "Male", "O+", "9847012345", "aarav.nair@mail.com", "Kottayam"),
        ("Meera Thomas", 28, "Female", "A+", "9846123456", "meera.t@mail.com", "Changanassery"),
        ("Rahul Menon", 45, "Male", "B+", "9895234567", "rahul.m@mail.com", "Ettumanoor"),
        ("Anjali Pillai", 52, "Female", "AB+", "9447345678", "anjali.p@mail.com", "Pala"),
        ("Joseph Mathew", 61, "Male", "O-", "9744456789", "joseph.m@mail.com", "Kanjirappally"),
        ("Fathima Beevi", 39, "Female", "B-", "9605567890", "fathima.b@mail.com", "Erattupetta"),
        ("Vishnu Kumar", 23, "Male", "A-", "8921678901", "vishnu.k@mail.com", "Kottayam"),
        ("Sneha Varghese", 31, "Female", "O+", "9072789012", "sneha.v@mail.com", "Vaikom"),
        ("Arjun Das", 8, "Male", "A+", "9961890123", "arjun.d@mail.com", "Kumarakom"),
        ("Lakshmi Iyer", 67, "Female", "B+", "9539901234", "lakshmi.i@mail.com", "Thiruvalla"),
        ("Mohammed Ashraf", 49, "Male", "AB-", "9388012345", "ashraf.m@mail.com", "Mundakayam"),
        ("Diya Sebastian", 5, "Female", "O+", "9496123450", "diya.s@mail.com", "Kottayam"),
    ]
    for p in patients:
        db.execute("INSERT INTO patients(name,age,gender,blood_group,phone,email,address) VALUES(?,?,?,?,?,?,?)", p)
    doctors = [
        ("Dr. Priya Raghavan", "Cardiology", "9447000001", "priya@medicare.com", "Mon-Fri 9AM-4PM"),
        ("Dr. Sanjay Kurian", "Orthopaedics", "9447000002", "sanjay@medicare.com", "Mon-Sat 10AM-5PM"),
        ("Dr. Neha Abraham", "Paediatrics", "9447000003", "neha@medicare.com", "Mon-Fri 8AM-2PM"),
        ("Dr. Faisal Rahman", "General Medicine", "9447000004", "faisal@medicare.com", "Daily 9AM-6PM"),
        ("Dr. Annie George", "Gynaecology", "9447000005", "annie@medicare.com", "Tue-Sat 10AM-3PM"),
        ("Dr. Vikram Shenoy", "Neurology", "9447000006", "vikram@medicare.com", "Mon/Wed/Fri 11AM-5PM"),
    ]
    for x in doctors:
        db.execute("INSERT INTO doctors(name,specialization,phone,email,availability) VALUES(?,?,?,?,?)", x)
    appts = [  # patient, doctor, day offset, time, reason, status
        (1, 1, 0, "09:30", "Chest pain check-up", "Scheduled"), (3, 4, 0, "10:15", "Fever and cold", "Scheduled"),
        (9, 3, 0, "11:00", "Vaccination", "Scheduled"), (5, 6, 0, "14:30", "Recurring headache", "Scheduled"),
        (2, 5, 1, "10:00", "Prenatal consultation", "Scheduled"), (7, 2, 1, "12:00", "Knee pain", "Scheduled"),
        (10, 1, 2, "09:00", "Blood pressure review", "Scheduled"), (11, 4, 3, "15:00", "Diabetes follow-up", "Scheduled"),
        (12, 3, 4, "10:45", "Routine growth check", "Scheduled"), (4, 5, 5, "11:30", "Annual screening", "Scheduled"),
        (6, 4, -1, "09:45", "Viral fever", "Completed"), (8, 5, -2, "10:30", "Consultation", "Completed"),
        (1, 6, -3, "13:00", "Migraine", "Completed"), (3, 2, -4, "16:00", "Back pain", "Completed"),
        (5, 1, -5, "09:15", "ECG review", "Completed"), (7, 4, -6, "12:30", "Stomach ache", "Cancelled"),
        (2, 3, -7, "11:15", "Child fever", "Completed"), (9, 3, -9, "10:00", "Cough", "Cancelled"),
    ]
    for p, dr, off, t, r, st in appts:
        db.execute("INSERT INTO appointments(patient_id,doctor_id,date,time,reason,status) VALUES(?,?,?,?,?,?)",
                   (p, dr, d(off), t, r, st))
    records = [
        (6, 4, -1, "Viral fever", "Paracetamol 500mg, fluids, rest", -1), (8, 5, -2, "Iron deficiency anaemia", "Iron + folic acid tablets", 14),
        (1, 6, -3, "Migraine", "Sumatriptan 50mg, avoid triggers", 10), (3, 2, -4, "Lumbar strain", "Physiotherapy, Diclofenac gel", 7),
        (5, 1, -5, "Hypertension", "Amlodipine 5mg daily", 21), (2, 3, -7, "Upper respiratory infection", "Amoxicillin syrup 5 days", -2),
        (11, 4, -10, "Type 2 diabetes", "Metformin 500mg twice daily", 3), (10, 1, -12, "Mild arrhythmia", "Beta blocker, Holter test", 5),
    ]
    for p, dr, off, dg, rx, fu in records:
        db.execute("INSERT INTO records(patient_id,doctor_id,date,diagnosis,prescription,follow_up) VALUES(?,?,?,?,?,?)",
                   (p, dr, d(off), dg, rx, d(fu)))
    bills = [
        (6, "Consultation + medicines", 850, "Paid", -1), (8, "Consultation + blood tests", 1800, "Paid", -2),
        (1, "Neurology consultation", 1200, "Pending", -3), (3, "Orthopaedic consultation + X-ray", 2400, "Pending", -4),
        (5, "ECG + cardiology consultation", 3100, "Paid", -5), (2, "Paediatric consultation", 600, "Paid", -7),
        (11, "HbA1c + consultation", 1450, "Pending", -10), (10, "Holter monitoring", 5200, "Pending", -12),
        (4, "Health check package", 7500, "Paid", -15), (7, "Pharmacy", 430, "Paid", -20),
    ]
    for p, desc, amt, st, off in bills:
        db.execute("INSERT INTO billing(patient_id,description,amount,status,date) VALUES(?,?,?,?,?)", (p, desc, amt, st, d(off)))
