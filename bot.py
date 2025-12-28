import sqlite3
from telegram import Update, ReplyKeyboardMarkup, InputFile
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from ai_helper import ai_answer

# ================== الإعدادات ==================
BOT_TOKEN = "8550876517:AAEiXfz802hcs5u7CiGYdszSnGpIZV_0MRE"
ADMIN_ID = 7272031237
DB_NAME = "students.db"
ABSENCE_LIMIT = 3
FILES_DIR = "files"

# ================== قاعدة البيانات ==================
conn = sqlite3.connect(DB_NAME, check_same_thread=False)
cur = conn.cursor()

# ================== الحالات ==================
ASK_NAME = 1
ASK_CODE = 2
ASK_AI = 3
ADMIN_GRADE_STUDENT = 10
ADMIN_GRADE_SUBJECT = 11
ADMIN_GRADE_TYPE = 12
ADMIN_GRADE_VALUE = 13
ADMIN_ABS_STUDENT = 20
ADMIN_ABS_SUBJECT = 21

# ================== متغيرات ==================
user_state = {}
temp = {}
verified_users = {}

# ================== القوائم ==================
student_menu = ReplyKeyboardMarkup(
    [
        ["📊 تقريري"],
        ["📘 الدرجات"],
        ["📅 الجدول", "📚 الملازم"],
        ["❓ اسأل عن مادة"]
    ],
    resize_keyboard=True
)

admin_menu = ReplyKeyboardMarkup(
    [
        ["⚠ إدارة الغياب", "📝 إدخال درجات"],
        ["📊 تقريري"],
        ["📘 الدرجات"],
        ["📅 الجدول", "📚 الملازم"],
        ["❓ اسأل عن مادة"]
    ],
    resize_keyboard=True
)

# ================== start ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    cur.execute("SELECT id FROM students WHERE telegram_id=?", (user_id,))
    row = cur.fetchone()

    if row:
        verified_users[user_id] = row[0]
        await update.message.reply_text(
            "👋 أهلاً بعودتك",
            reply_markup=admin_menu if user_id == ADMIN_ID else student_menu
        )
        return

    user_state[user_id] = ASK_NAME
    await update.message.reply_text("✍ اكتب اسمك الثلاثي:")

# ================== الرسائل ==================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()

    # ===== تسجيل الدخول =====
    if user_state.get(user_id) == ASK_NAME:
        temp[user_id] = {"name": text}
        user_state[user_id] = ASK_CODE
        await update.message.reply_text("🔐 اكتب الكود:")
        return

    if user_state.get(user_id) == ASK_CODE:
        cur.execute(
            "SELECT id FROM students WHERE full_name=? AND code=?",
            (temp[user_id]["name"], text)
        )
        student = cur.fetchone()

        if student:
            cur.execute(
                "UPDATE students SET telegram_id=? WHERE id=?",
                (user_id, student[0])
            )
            conn.commit()

            verified_users[user_id] = student[0]
            user_state[user_id] = None

            await update.message.reply_text(
                "✅ تم تسجيل الدخول",
                reply_markup=admin_menu if user_id == ADMIN_ID else student_menu
            )
        else:
            await update.message.reply_text("❌ الاسم أو الكود غير صحيح")
        return

    # ===== تقرير =====
    if text == "📊 تقريري":
        if user_id not in verified_users:
            await update.message.reply_text("❌ سجل دخولك أولاً")
            return

        sid = verified_users[user_id]
        report = "📊 تقريرك الدراسي\n\n"

        cur.execute("SELECT id, name FROM subjects")
        for sub_id, sub_name in cur.fetchall():
            report += f"📘 {sub_name}\n"

            for t, label in [("quiz", "📝 كويز"), ("mid", "📘 ميد"), ("saai", "📈 سعي")]:
                cur.execute(
                    "SELECT grade FROM grades WHERE student_id=? AND subject_id=? AND type=?",
                    (sid, sub_id, t)
                )
                g = cur.fetchone()
                report += f"{label}: {g[0] if g else '—'}\n"

            cur.execute(
                "SELECT count FROM absences WHERE student_id=? AND subject_id=?",
                (sid, sub_id)
            )
            a = cur.fetchone()
            report += f"⚠ غياب: {a[0] if a else 0}\n\n"

        await update.message.reply_text(report)
        return

    # ===== AI =====
    if text == "❓ اسأل عن مادة":
        user_state[user_id] = ASK_AI
        await update.message.reply_text("✍ اكتب سؤالك:")
        return

    if user_state.get(user_id) == ASK_AI:
        await update.message.reply_text(ai_answer(text))
        user_state[user_id] = None
        return

    # ===== الملفات =====
    if text in ["📅 الجدول", "📚 الملازم"]:
        try:
            filename = "schedule.pdf" if text == "📅 الجدول" else "materials.pdf"
            await update.message.reply_document(
                InputFile(f"{FILES_DIR}/{filename}")
            )
        except:
            await update.message.reply_text("❌ الملف غير متوفر حالياً")
        return

    # ===== إدخال درجات (مشرف) =====
    if text == "📝 إدخال درجات" and user_id == ADMIN_ID:
        cur.execute("SELECT full_name FROM students")
        await update.message.reply_text(
            "اختر الطالب:",
            reply_markup=ReplyKeyboardMarkup([[s[0]] for s in cur.fetchall()], resize_keyboard=True)
        )
        user_state[user_id] = ADMIN_GRADE_STUDENT
        return

    if user_state.get(user_id) == ADMIN_GRADE_STUDENT:
        temp[user_id] = {"student": text}
        cur.execute("SELECT name FROM subjects")
        await update.message.reply_text(
            "اختر المادة:",
            reply_markup=ReplyKeyboardMarkup([[s[0]] for s in cur.fetchall()], resize_keyboard=True)
        )
        user_state[user_id] = ADMIN_GRADE_SUBJECT
        return

    if user_state.get(user_id) == ADMIN_GRADE_SUBJECT:
        temp[user_id]["subject"] = text
        await update.message.reply_text(
            "اختر نوع الدرجة:",
            reply_markup=ReplyKeyboardMarkup([["📝 كويز"], ["📘 ميد"], ["📈 سعي"]], resize_keyboard=True)
        )
        user_state[user_id] = ADMIN_GRADE_TYPE
        return

    if user_state.get(user_id) == ADMIN_GRADE_TYPE:
        temp[user_id]["type"] = {"📝 كويز": "quiz", "📘 ميد": "mid", "📈 سعي": "saai"}[text]
        user_state[user_id] = ADMIN_GRADE_VALUE
        await update.message.reply_text("اكتب الدرجة:")
        return

    if user_state.get(user_id) == ADMIN_GRADE_VALUE:
        cur.execute("SELECT id FROM students WHERE full_name=?", (temp[user_id]["student"],))
        sid = cur.fetchone()[0]
        cur.execute("SELECT id FROM subjects WHERE name=?", (temp[user_id]["subject"],))
        subid = cur.fetchone()[0]

        cur.execute(
            "INSERT OR REPLACE INTO grades (student_id, subject_id, type, grade) VALUES (?, ?, ?, ?)",
            (sid, subid, temp[user_id]["type"], text)
        )
        conn.commit()

        await update.message.reply_text("✅ تم حفظ الدرجة")
        user_state[user_id] = None
        return

# ================== تشغيل ==================
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()