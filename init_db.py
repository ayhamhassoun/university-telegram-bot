import sqlite3

DB_NAME = "students.db"

conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

# =========================
# جدول الطلاب
# =========================
cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL UNIQUE,
    code TEXT NOT NULL,
    telegram_id INTEGER
)
""")

# =========================
# جدول المواد
# =========================
cur.execute("""
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
)
""")

# =========================
# جدول الدرجات
# =========================
cur.execute("""
CREATE TABLE IF NOT EXISTS grades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    type TEXT NOT NULL,       -- quiz / mid / saai
    grade REAL,
    UNIQUE(student_id, subject_id, type)
)
""")

# =========================
# جدول الغياب
# =========================
cur.execute("""
CREATE TABLE IF NOT EXISTS absences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    count INTEGER DEFAULT 0,
    warning_sent INTEGER DEFAULT 0
)
""")

conn.commit()
conn.close()

print("✅ تم إنشاء قاعدة البيانات بنجاح")