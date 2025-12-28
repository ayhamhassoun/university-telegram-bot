import sqlite3

DB_NAME = "students.db"

# ✏ عدّل المواد هنا فقط
SUBJECTS = [
    "البرمجة الكائنية",
    "المعالجات الدقيقة - نظري",
    "المعالجات الدقيقة - عملي",
    "الطرق العددية - نظري",
    "الطرق العددية - عملي",
    "الإدارة الإلكترونية",
    "تحليل وتصميم خوارزميات",
    "اللغة العربية"
]

conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

# إدخال المواد بدون تكرار
for subject in SUBJECTS:
    cur.execute(
        "INSERT OR IGNORE INTO subjects (name) VALUES (?)",
        (subject,)
    )

conn.commit()
conn.close()

print("✅ تم تحديث المواد بنجاح")