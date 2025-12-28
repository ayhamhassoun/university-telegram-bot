import sqlite3
from telegram import Bot

# =========================
# الإعدادات
# =========================
BOT_TOKEN = "8550876517:AAEiXfz802hcs5u7CiGYdszSnGpIZV_0MRE"
DB_NAME = "students.db"
ABSENCE_LIMIT = 3  # حد الغياب

bot = Bot(token=BOT_TOKEN)

# =========================
# بيانات الإدخال (عدّل هنا)
# =========================
# الاسم الكامل، اسم المادة، عدد الغيابات المضافة
ABSENCE_DATA = [
    ("علي حازم محمد", "البرمجة الكائنية", 1),
    # ("اسم طالب", "اسم مادة", 1),
]

# =========================
# التنفيذ
# =========================
conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

for full_name, subject_name, added_absence in ABSENCE_DATA:
    # جلب الطالب
    cur.execute("SELECT id, telegram_id FROM students WHERE full_name=?", (full_name,))
    student = cur.fetchone()
    if not student:
        print(f"❌ الطالب غير موجود: {full_name}")
        continue

    student_id, telegram_id = student

    # جلب المادة
    cur.execute("SELECT id FROM subjects WHERE name=?", (subject_name,))
    subject = cur.fetchone()
    if not subject:
        print(f"❌ المادة غير موجودة: {subject_name}")
        continue

    subject_id = subject[0]

    # هل سجل غياب سابق؟
    cur.execute(
        "SELECT id, count, warning_sent FROM absences WHERE student_id=? AND subject_id=?",
        (student_id, subject_id)
    )
    record = cur.fetchone()

    if record:
        absence_id, count, warning_sent = record
        new_count = count + added_absence

        cur.execute(
            "UPDATE absences SET count=? WHERE id=?",
            (new_count, absence_id)
        )
    else:
        new_count = added_absence
        warning_sent = 0
        cur.execute(
            "INSERT INTO absences (student_id, subject_id, count, warning_sent) VALUES (?, ?, ?, 0)",
            (student_id, subject_id, new_count)
        )

    print(f"📌 {full_name} - {subject_name}: غياب = {new_count}")

    # تحذير تلقائي
    if new_count >= ABSENCE_LIMIT and not warning_sent and telegram_id:
        try:
            bot.send_message(
                chat_id=telegram_id,
                text=(
                    "⚠ تحذير غياب\n\n"
                    f"المادة: {subject_name}\n"
                    f"عدد الغيابات: {new_count}\n\n"
                    "يرجى الانتباه لتجنب الحرمان."
                )
            )
            cur.execute(
                "UPDATE absences SET warning_sent=1 WHERE student_id=? AND subject_id=?",
                (student_id, subject_id)
            )
            print(f"📩 تم إرسال تحذير إلى {full_name}")
        except Exception as e:
            print(f"❌ فشل إرسال التحذير: {e}")

conn.commit()
conn.close()

print("✅ انتهى تحديث الغياب")