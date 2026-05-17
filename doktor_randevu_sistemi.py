import sqlite3
import os
import uuid
import random
from datetime import datetime, date

# =====================================================================
# DATABASE MANAGER
# =====================================================================
class DBManager:
    """Handles SQLite database connection and initialization."""
    _instance = None

    def __new__(cls, db_name="randevu_sistemi.db"):
        if cls._instance is None:
            cls._instance = super(DBManager, cls).__new__(cls)
            cls._instance.db_name = db_name
            cls._instance.init_db()
        return cls._instance

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    id TEXT PRIMARY KEY, 
                    tc_kimlik TEXT NOT NULL, 
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS doctors (
                    id TEXT PRIMARY KEY,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    specialization TEXT NOT NULL,
                    available_from TEXT NOT NULL,
                    available_to TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS appointments (
                    id TEXT PRIMARY KEY,
                    patient_id TEXT NOT NULL,
                    doctor_id TEXT NOT NULL,
                    datetime TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (patient_id) REFERENCES patients (id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors (id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clinical_notes (
                    id TEXT PRIMARY KEY,
                    patient_name TEXT NOT NULL,
                    note_content TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            ''')
            conn.commit()

    def execute_query(self, query, params=()):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid

    def fetch_all(self, query, params=()):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()

    def fetch_one(self, query, params=()):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchone()


# =====================================================================
# MODELS
# =====================================================================
class BaseModel:
    """Base class for all domain models providing common attributes."""
    def __init__(self, obj_id=None, created_at=None):
        self._id = obj_id if obj_id else f"#ID-{random.randint(1000, 9999)}"
        self._created_at = created_at if created_at else datetime.now().isoformat()

    def get_id(self): return self._id
    def get_created_at(self): return self._created_at
    def set_id(self, new_id): self._id = new_id
    def set_created_at(self, date_str): self._created_at = date_str

    def to_dict(self):
        return {"id": self._id, "created_at": self._created_at}

class Patient(BaseModel):
    def __init__(self, tc_kimlik: str, first_name: str, last_name: str, phone: str, obj_id=None, created_at=None):
        super().__init__(obj_id, created_at)
        self._tc_kimlik = tc_kimlik
        self._first_name = first_name
        self._last_name = last_name
        self._phone = phone

    def get_tc_kimlik(self): return self._tc_kimlik
    def get_first_name(self): return self._first_name
    def get_last_name(self): return self._last_name
    def get_full_name(self): return f"{self._first_name} {self._last_name}"
    def get_phone(self): return self._phone
    def get_display_info(self): return f"{self.get_full_name()} - TC: {self._tc_kimlik}"

class Doctor(BaseModel):
    def __init__(self, first_name: str, last_name: str, specialization: str, from_time: str, to_time: str, obj_id=None, created_at=None):
        super().__init__(obj_id, created_at)
        self._first_name = first_name
        self._last_name = last_name
        self._specialization = specialization
        self._available_from = from_time
        self._available_to = to_time

    def get_first_name(self): return self._first_name
    def get_last_name(self): return self._last_name
    def get_full_name(self): return f"{self._first_name} {self._last_name}"
    def get_specialization(self): return self._specialization
    def get_availability(self): return f"{self._available_from} - {self._available_to}"
    def get_available_from(self): return self._available_from
    def get_available_to(self): return self._available_to
    def get_display_info(self): return f"Dr. {self.get_full_name()} - {self._specialization}"

class Appointment(BaseModel):
    def __init__(self, patient_id: str, doctor_id: str, datetime_str: str, status: str = "PLANLANDI", obj_id=None, created_at=None):
        super().__init__(obj_id, created_at)
        self._patient_id = patient_id
        self._doctor_id = doctor_id
        self._datetime = datetime_str
        self._status = status

    def get_patient_id(self): return self._patient_id
    def get_doctor_id(self): return self._doctor_id
    def get_datetime(self): return self._datetime
    def get_status(self): return self._status
    def set_patient_id(self, p_id): self._patient_id = p_id
    def set_doctor_id(self, d_id): self._doctor_id = d_id
    def set_datetime(self, dt_str): self._datetime = dt_str
    def set_status(self, status): self._status = status

class Message(BaseModel):
    def __init__(self, sender_name: str, content: str, obj_id=None, created_at=None):
        super().__init__(obj_id, created_at)
        self._sender_name = sender_name
        self._content = content

    def get_sender_name(self): return self._sender_name
    def get_content(self): return self._content
    def get_timestamp(self): return self.get_created_at()


# =====================================================================
# SERVICES
# =====================================================================
class PatientService:
    def __init__(self):
        self.db = DBManager()

    def add_patient(self, tc_kimlik: str, f_name: str, l_name: str, phone: str) -> Patient:
        patient = Patient(tc_kimlik, f_name, l_name, phone)
        query = "INSERT INTO patients (id, tc_kimlik, first_name, last_name, phone, created_at) VALUES (?, ?, ?, ?, ?, ?)"
        self.db.execute_query(query, (patient.get_id(), patient.get_tc_kimlik(), patient.get_first_name(), patient.get_last_name(), patient.get_phone(), patient.get_created_at()))
        return patient

    def get_all_patients(self) -> list:
        query = "SELECT * FROM patients"
        rows = self.db.fetch_all(query)
        return [Patient(obj_id=row[0], tc_kimlik=row[1], first_name=row[2], last_name=row[3], phone=row[4], created_at=row[5]) for row in rows]

    def search_patient(self, keyword: str) -> list:
        query = "SELECT * FROM patients WHERE tc_kimlik LIKE ? OR first_name LIKE ? OR last_name LIKE ?"
        rows = self.db.fetch_all(query, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
        return [Patient(obj_id=row[0], tc_kimlik=row[1], first_name=row[2], last_name=row[3], phone=row[4], created_at=row[5]) for row in rows]

    def update_patient(self, p_id: str, tc_kimlik: str, f_name: str, l_name: str, phone: str):
        query = "UPDATE patients SET tc_kimlik = ?, first_name = ?, last_name = ?, phone = ? WHERE id = ?"
        self.db.execute_query(query, (tc_kimlik, f_name, l_name, phone, p_id))

    def delete_patient(self, p_id: str):
        query = "DELETE FROM patients WHERE id = ?"
        self.db.execute_query(query, (p_id,))

class DoctorService:
    def __init__(self):
        self.db = DBManager()

    def add_doctor(self, f_name: str, l_name: str, specialization: str, from_time: str, to_time: str) -> Doctor:
        doctor = Doctor(f_name, l_name, specialization, from_time, to_time)
        query = "INSERT INTO doctors (id, first_name, last_name, specialization, available_from, available_to, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)"
        self.db.execute_query(query, (doctor.get_id(), doctor.get_first_name(), doctor.get_last_name(), doctor.get_specialization(), doctor.get_available_from(), doctor.get_available_to(), doctor.get_created_at()))
        return doctor

    def get_all_doctors(self) -> list:
        query = "SELECT * FROM doctors"
        rows = self.db.fetch_all(query)
        return [Doctor(obj_id=row[0], first_name=row[1], last_name=row[2], specialization=row[3], from_time=row[4], to_time=row[5], created_at=row[6]) for row in rows]

    def get_available_doctors(self) -> list:
        return self.get_all_doctors()

    def update_doctor(self, d_id: str, f_name: str, l_name: str, specialization: str, from_time: str, to_time: str):
        query = "UPDATE doctors SET first_name = ?, last_name = ?, specialization = ?, available_from = ?, available_to = ? WHERE id = ?"
        self.db.execute_query(query, (f_name, l_name, specialization, from_time, to_time, d_id))

    def delete_doctor(self, d_id: str):
        query = "DELETE FROM doctors WHERE id = ?"
        self.db.execute_query(query, (d_id,))

class AppointmentService:
    def __init__(self):
        self.db = DBManager()

    def add_appointment(self, patient_id: str, doctor_id: str, datetime_str: str) -> Appointment:
        # التحقق من تضارب المواعيد: هل الطبيب لديه موعد نشط في نفس الوقت؟
        check_query = "SELECT COUNT(*) FROM appointments WHERE doctor_id = ? AND datetime = ? AND status = 'PLANLANDI'"
        overlap_count = self.db.fetch_one(check_query, (doctor_id, datetime_str))[0]
        if overlap_count > 0:
            raise ValueError("Bu doktorun bu saatte zaten bir randevusu bulunmaktadır.")

        app = Appointment(patient_id, doctor_id, datetime_str)
        query = "INSERT INTO appointments (id, patient_id, doctor_id, datetime, status, created_at) VALUES (?, ?, ?, ?, ?, ?)"
        self.db.execute_query(query, (app.get_id(), app.get_patient_id(), app.get_doctor_id(), app.get_datetime(), app.get_status(), app.get_created_at()))
        return app

    def cancel_appointment(self, app_id: str):
        query = "UPDATE appointments SET status = ? WHERE id = ?"
        self.db.execute_query(query, ("İPTAL EDİLDİ", app_id))

    def delete_appointment(self, app_id: str):
        query = "DELETE FROM appointments WHERE id = ?"
        self.db.execute_query(query, (app_id,))

    def get_all_appointments(self) -> list:
        query = "SELECT * FROM appointments"
        rows = self.db.fetch_all(query)
        return [Appointment(obj_id=row[0], patient_id=row[1], doctor_id=row[2], datetime_str=row[3], status=row[4], created_at=row[5]) for row in rows]

    def get_today_appointments(self) -> list:
        today_str = date.today().strftime("%Y-%m-%d")
        query = "SELECT * FROM appointments WHERE datetime LIKE ?"
        rows = self.db.fetch_all(query, (f"{today_str}%",))
        return [Appointment(obj_id=row[0], patient_id=row[1], doctor_id=row[2], datetime_str=row[3], status=row[4], created_at=row[5]) for row in rows]

    def calculate_occupancy(self) -> float:
        today_apps = self.get_today_appointments()
        query = "SELECT COUNT(*) FROM doctors"
        row = self.db.fetch_one(query)
        doctor_count = row[0] if row else 0
        if doctor_count == 0:
            return 0.0
        total_slots = doctor_count * 8
        return min((len(today_apps) / total_slots) * 100, 100.0)

class ClinicalNoteService:
    def __init__(self):
        self.db = DBManager()

    def add_note(self, patient_name: str, content: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = "INSERT INTO clinical_notes (id, patient_name, note_content, timestamp) VALUES (?, ?, ?, ?)"
        note_id = f"#NOTE-{random.randint(100, 999)}"
        self.db.execute_query(query, (note_id, patient_name, content, timestamp))

    def get_all_notes(self) -> list:
        query = "SELECT * FROM clinical_notes ORDER BY timestamp DESC"
        return self.db.fetch_all(query)



# =====================================================================
# SYSTEM INITIALIZATION & SEEDING
# =====================================================================
def seed_database(services):
    """Adds some initial data if the database is empty."""
    db = DBManager()
    count = db.fetch_one("SELECT COUNT(*) FROM doctors")[0]
    if count == 0:
        print("Veritabanı boş. Veri ekleniyor...")
        services['doctor'].add_doctor("Ali", "Veli", "Kardiyoloji", "09:00", "17:00")
        p1 = services['patient'].add_patient("12345678901", "Mehmet", "Yılmaz", "05551234567")
        
        today_str = date.today().strftime("%Y-%m-%d %H:%M")
        docs = services['doctor'].get_all_doctors()
        if docs:
            services['appointment'].add_appointment(p1.get_id(), docs[0].get_id(), today_str)

def initialize_system():
    DBManager("randevu_sistemi.db")
    services = {
        'patient': PatientService(),
        'doctor': DoctorService(),
        'appointment': AppointmentService(),
        'note': ClinicalNoteService()
    }
    seed_database(services)
    return services