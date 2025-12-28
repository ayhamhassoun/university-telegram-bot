# ai_helper.py

SUBJECT_KEYWORDS = {
    "البرمجة الكائنية": ["class", "object", "inheritance", "polymorphism", "encapsulation"],
    "تحليل وتصميم خوارزميات": ["algorithm", "complexity", "big o", "recursion"],
    "المعالجات الدقيقة": ["microprocessor", "register", "assembly", "cpu"],
    "الطرق العددية": ["numerical", "iteration", "error", "newton"],
    "الإدارة الإلكترونية": ["management", "system", "e-government"],
    "اللغة العربية": ["فاعل", "مفعول", "إعراب", "نحو"]
}

def ai_answer(question: str) -> str:
    q = question.lower()

    for subject, keywords in SUBJECT_KEYWORDS.items():
        for key in keywords:
            if key in q:
                return (
                    f"📘 المادة: {subject}\n\n"
                    "سؤالك ضمن المنهج الدراسي.\n"
                    "الشرح المختصر:\n"
                    f"يرجى مراجعة محاضرات {subject} أو الملزمة الخاصة بها.\n\n"
                    "إذا تحب شرح تفصيلي، حاول تصيغ السؤال بدقة أكثر."
                )

    return (
        "❌ عذرًا، سؤالك خارج نطاق مواد الجامعة.\n\n"
        "هذا البوت مخصص فقط للإجابة عن الأسئلة الجامعية."
    )