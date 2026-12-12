# مساعدي (Musaedi) — مساعد ذكاء اصطناعي عربي صغير بلغة بايثون
# ============================================================
# مشروع تعليمي مفتوح المصدر: اسأل، لخّص، واسأل عن قاعات أفراح كمثال على القواميس.
# الجديد هنا: سجل المحادثة بيتحفظ في ملف history.json،
# ولما تشغّل البرنامج تاني بيرجع يكمل من حيث وقفت.
# وكمان فيه قاموس لقاعات ليلة العُمر تقدر تسأل عنه.
#
# التشغيل زي قبل كده بالظبط (نفس المفتاح ونفس المكتبة):
#   1. طلّع مفتاح من: https://dev.meta.ai  (API keys ← Create API key)
#   2. ثبّت المكتبة مرة واحدة:  pip install openai
#   3. شغّل كده (حط مفتاحك مكان XXX):
#        على ويندوز:  set MODEL_API_KEY=XXX  ثم  python musaedi.py
#        على ماك/لينكس:  MODEL_API_KEY=XXX python musaedi.py
#
# جرّب بعد التشغيل: اسأل «إيه هي قاعة أخناتون؟» أو اكتب «القاعات».

import json
import os

API_KEY = os.environ.get("MODEL_API_KEY")
MODEL = "muse-spark-1.3"
HISTORY_FILE = "history.json"

SYSTEM_PROMPT = (
    "أنت «مساعدي»، مساعد ذكي بيرد بالعربية المصرية البسيطة. "
    "ردودك قصيرة وواضحة، من غير حشو. لو مش متأكد من حاجة، قول مش متأكد."
)

# --- الدرس الثالث: القاموس ---
# القاعة بقت قاموس: كل معلومة ليها اسم (مفتاح) وقيمة.
HALLS = [
    {"name": "أخناتون", "venue": "دار المراسم", "city": "الزمالك",
     "capacity": 600, "price_from": 242500},
    {"name": "إيزيس", "venue": "دار المراسم", "city": "الزمالك",
     "capacity": 300, "price_from": 145500},
    {"name": "اللوتس", "venue": "دار المراسم", "city": "الزمالك",
     "capacity": 200, "price_from": 42500},
]


def find_hall(name):
    """يدوّر على قاعة بالاسم ويرجع قاموسها، أو None لو مش موجودة."""
    for hall in HALLS:
        if hall["name"] == name:
            return hall
    return None


def describe_hall(hall):
    """يحوّل قاموس القاعة لجملة عربي بسيطة."""
    return (
        f"قاعة {hall['name']} في {hall['venue']} ({hall['city']}): "
        f"بتسع لحد {hall['capacity']} فرد، "
        f"والسعر بيبدأ من {hall['price_from']:,} جنيه."
    )


# --- الدرس الثالث: الملفات ---
# السجل بيتخزن كقائمة قواميس في ملف JSON.
def load_history():
    """يحمّل سجل المحادثة من الملف، أو يبدأ سجل جديد لو مفيش ملف."""
    if not os.path.exists(HISTORY_FILE):
        return [{"role": "developer", "content": SYSTEM_PROMPT}]
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_history(history):
    """يحفظ سجل المحادثة في الملف."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


history = load_history()


def ask(question):
    """يسأل النموذج سؤالاً ويرجع إجابته نصاً، ويحفظ السجل بعد كل رد."""
    try:
        from openai import OpenAI
    except ImportError:
        return "مكتبة openai مش مثبّتة. نفّذ الأول: pip install openai وبعدها شغّلني تاني."
    history.append({"role": "user", "content": question})
    client = OpenAI(base_url="https://api.meta.ai/v1", api_key=API_KEY)
    response = client.chat.completions.create(model=MODEL, messages=history)
    answer = response.choices[0].message.content
    history.append({"role": "assistant", "content": answer})
    save_history(history)
    return answer


def summarize(text):
    """يلخّص نصاً طويلاً في 3 نقاط."""
    prompt = "لخّص النص ده في 3 نقاط قصيرة بالعربي:\n\n" + text
    return ask(prompt)


def main():
    if not API_KEY:
        print("المفتاح مش موجود.")
        print("حط MODEL_API_KEY قبل ما تشغّل، زي ما هو مكتوب في أول الملف.")
        print("المفتاح بيطلع من: https://dev.meta.ai")
        return

    print("أهلاً! أنا مساعدي — ودلوقتي بفتكر حتى بعد ما أقفل.")
    print("اكتب سؤالك، أو «لخّص» وبعدها الصق النص،")
    print("أو «القاعات» عشان تشوف قاعات دار المراسم، أو «خروج» عشان تقفل.")
    while True:
        user_input = input("\nأنت: ").strip()
        if user_input in ("خروج", "exit", "quit"):
            save_history(history)
            print("حفظت كلامنا في history.json. مع السلامة، نتقابل في الدرس الجاي.")
            break
        if not user_input:
            continue
        if user_input == "لخّص":
            text = input("الصق النص هنا: ").strip()
            print("\nمساعدي:", summarize(text))
        elif user_input == "القاعات":
            for hall in HALLS:
                print("-", describe_hall(hall))
        elif user_input.startswith("قاعة "):
            hall = find_hall(user_input.replace("قاعة ", "").strip())
            if hall:
                print("\nمساعدي:", describe_hall(hall))
            else:
                print("\nمساعدي: مش لاقي القاعة دي عندي. جرّب: أخناتون، إيزيس، اللوتس.")
        else:
            print("\nمساعدي:", ask(user_input))


if __name__ == "__main__":
    main()
