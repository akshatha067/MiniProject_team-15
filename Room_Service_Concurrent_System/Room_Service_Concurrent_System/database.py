import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("service_system.db")

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=20, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 20000")
    return conn

def init_db():
    conn = get_db()
    conn.execute("PRAGMA journal_mode = WAL")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS students (
        student_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        room_no TEXT NOT NULL,
        roommate TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS technicians (
        technician_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        skill TEXT NOT NULL,
        phone TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS service_requests (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        category TEXT NOT NULL,
        subcategory TEXT NOT NULL,
        description TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Pending'
            CHECK(status IN ('Pending','In Process','Completed')),
        technician_id INTEGER,
        created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
        updated_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
        FOREIGN KEY(student_id) REFERENCES students(student_id),
        FOREIGN KEY(technician_id) REFERENCES technicians(technician_id)
    );
    CREATE INDEX IF NOT EXISTS idx_requests_status ON service_requests(status);
    CREATE INDEX IF NOT EXISTS idx_requests_student ON service_requests(student_id);
    """)
    count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    if count == 0:
        first_names = ["Aarav","Ananya","Aditya","Aishwarya","Akash","Amrutha","Arjun","Bhavana","Chetan","Deepa",
                       "Darshan","Divya","Gagan","Harsha","Ishita","Karthik","Kavya","Manoj","Megha","Nikhil",
                       "Pooja","Pranav","Rahul","Rashmi","Rohan","Sahana","Sanjay","Shreya","Siddharth","Sneha",
                       "Tanvi","Tejas","Uday","Vaishnavi","Varun","Vijay","Yash","Aditi","Anil","Chaitra",
                       "Dhanush","Keerthi","Mohan","Nandini","Pallavi","Ritu","Suresh","Trisha","Vivek","Zoya"]
        rows = []
        for i, name in enumerate(first_names, 1):
            floor = 1 + ((i-1)//10)
            room = f"{floor}{((i-1)%10)+1:02d}"
            roommate = first_names[i] if i < len(first_names) else first_names[0]
            rows.append((i, f"{name} Student", f"student{i:02d}@college.edu", room, roommate + " Student"))
        conn.executemany("INSERT INTO students VALUES (?,?,?,?,?)", rows)
    tech_count = conn.execute("SELECT COUNT(*) FROM technicians").fetchone()[0]
    if tech_count == 0:
        techs = [
            ("Ravi Kumar", "Plumbing", "9876500001"),
            ("Suresh Patil", "Plumbing", "9876500002"),
            ("Manoj Hegde", "Electrician", "9876500003"),
            ("Kiran Rao", "Electrician", "9876500004"),
            ("Anil Naik", "Room Service", "9876500005"),
            ("Ramesh Shetty", "Carpenter", "9876500006"),
            ("Prakash", "Laundry", "9876500007"),
            ("Vijay", "Painter", "9876500008"),
        ]
        conn.executemany("INSERT INTO technicians(name,skill,phone) VALUES (?,?,?)", techs)
    conn.commit()
    conn.close()
