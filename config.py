"""Entity definitions that drive the generic CRUD screens (hospital domain)."""
from database import query

def _ref(table):
    return lambda: [(r["id"], r["name"]) for r in query(f"SELECT id,name FROM {table} ORDER BY name")]

PAT, DOC = _ref("patients"), _ref("doctors")
# field = (column, label, kind, options, required); kind: text | int | number | date | email | combo | ref
ENTITIES = {
    "Patients": dict(
        table="patients",
        sql="SELECT id,name,age,gender,blood_group,phone,email,registered FROM patients",
        columns=[("name", "Name", 160), ("age", "Age", 50), ("gender", "Gender", 70), ("blood_group", "Blood", 60),
                 ("phone", "Phone", 110), ("email", "Email", 180), ("registered", "Registered", 90)],
        fields=[("name", "Full Name", "text", None, True), ("age", "Age", "int", None, False),
                ("gender", "Gender", "combo", ["Female", "Male", "Other"], True),
                ("blood_group", "Blood Group", "combo", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], False),
                ("phone", "Phone", "text", None, True), ("email", "Email", "email", None, False),
                ("address", "Address", "text", None, False)]),
    "Doctors": dict(
        table="doctors",
        sql="SELECT id,name,specialization,availability,phone,email FROM doctors",
        columns=[("name", "Name", 160), ("specialization", "Specialization", 140), ("availability", "Availability", 140),
                 ("phone", "Phone", 110), ("email", "Email", 180)],
        fields=[("name", "Name", "text", None, True), ("specialization", "Specialization", "text", None, True),
                ("availability", "Availability (e.g. Mon-Fri 9-5)", "text", None, False),
                ("phone", "Phone", "text", None, False), ("email", "Email", "email", None, False)]),
    "Appointments": dict(
        table="appointments",
        sql="""SELECT a.id,a.date,a.time,p.name AS patient,d.name AS doctor,a.reason,a.status
               FROM appointments a LEFT JOIN patients p ON p.id=a.patient_id
               LEFT JOIN doctors d ON d.id=a.doctor_id""",
        columns=[("date", "Date", 90), ("time", "Time", 60), ("patient", "Patient", 150), ("doctor", "Doctor", 150),
                 ("reason", "Reason", 200), ("status", "Status", 90)],
        fields=[("patient_id", "Patient", "ref", PAT, True), ("doctor_id", "Doctor", "ref", DOC, True),
                ("date", "Date", "date", None, True), ("time", "Time (HH:MM)", "text", None, True),
                ("reason", "Reason", "text", None, False),
                ("status", "Status", "combo", ["Scheduled", "Completed", "Cancelled"], True)]),
    "Medical Records": dict(
        table="records",
        sql="""SELECT r.id,r.date,p.name AS patient,d.name AS doctor,r.diagnosis,r.prescription,r.follow_up
               FROM records r LEFT JOIN patients p ON p.id=r.patient_id
               LEFT JOIN doctors d ON d.id=r.doctor_id""",
        columns=[("date", "Date", 90), ("patient", "Patient", 140), ("doctor", "Doctor", 130),
                 ("diagnosis", "Diagnosis", 170), ("prescription", "Prescription", 200), ("follow_up", "Follow-up", 90)],
        fields=[("patient_id", "Patient", "ref", PAT, True), ("doctor_id", "Doctor", "ref", DOC, False),
                ("date", "Visit Date", "date", None, True), ("diagnosis", "Diagnosis", "text", None, True),
                ("prescription", "Prescription", "text", None, False),
                ("follow_up", "Follow-up Date", "date", None, False)]),
    "Billing": dict(
        table="billing",
        sql="""SELECT b.id,b.date,p.name AS patient,b.description,b.amount,b.status
               FROM billing b LEFT JOIN patients p ON p.id=b.patient_id""",
        columns=[("date", "Date", 90), ("patient", "Patient", 160), ("description", "Description", 240),
                 ("amount", "Amount", 90), ("status", "Status", 80)],
        fields=[("patient_id", "Patient", "ref", PAT, True), ("description", "Description", "text", None, True),
                ("amount", "Amount", "number", None, True), ("date", "Date", "date", None, True),
                ("status", "Status", "combo", ["Pending", "Paid"], True)]),
}
