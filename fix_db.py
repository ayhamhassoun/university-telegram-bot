import sqlite3

conn = sqlite3.connect("students.db")
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE students ADD COLUMN telegram_id INTEGER")
    print("✅ تم إضافة عمود telegram_id بنجاح")
except Exception as e:
    print("⚠ العمود موجود مسبقاً أو حدث خطأ:", e)

conn.commit()
conn.close()