import sqlite3

def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            job_title TEXT,
            company TEXT,
            match_score INTEGER,
            skill_gaps TEXT,
            resume_suggestions TEXT,
            cover_letter TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_application(data: dict):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO applications 
        (date, job_title, company, match_score, skill_gaps, resume_suggestions, cover_letter)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        data["date"],
        data["job_title"],
        data["company"],
        data["match_score"],
        data["skill_gaps"],
        data["resume_suggestions"],
        data["cover_letter"]
    ))
    conn.commit()
    conn.close()

def get_all_applications():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY date DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows