# مساعدي (Musaedi) — مساعد ذكاء اصطناعي عربي صغير بلغة بايثون
# ============================================================
# مشروع تعليمي مفتوح المصدر: اسأل، لخّص، واسأل عن قاعات أفراح كمثال على القواميس.
#
# أوامر القاعات و«مساعدة» بتشتغل من غير مفتاح API ومن غير إنترنت.
# الأسئلة الحرة والتلخيص محتاجين مفتاح:
#   1. طلّع مفتاح من: https://dev.meta.ai  (API keys ← Create API key)
#   2. ثبّت المكتبة مرة واحدة:  pip install -r requirements.txt
#   3. شغّل كده (حط مفتاحك مكان XXX، والمفتاح عمره ما بيتحط في الكود):
#        على ويندوز:  set MODEL_API_KEY=XXX  ثم  python musaedi.py
#        على ماك/لينكس:  MODEL_API_KEY=XXX python musaedi.py

import json
import os

API_KEY = os.environ.get("MODEL_API_KEY")
MODEL = "muse-spark-1.3"
HISTORY_FILE = "history.json"

SYSTEM_PROMPT = (
    "أنت «مساعدي»، مساعد ذكي بيرد بالعربية المصرية البسيطة. "
    "ردودك قصيرة وواضحة، من غير حشو. لو مش متأكد من حاجة، قول مش متأكد."
)

# قاعات دار المراسم كمثال عملي على القواميس.
# الأسعار أسعار بداية منشورة على موقع الدار، وبتتغير حسب العدد والمنيو والتاريخ.
HALLS = [
    {"name": "أخناتون", "venue": "دار المراسم", "city": "الزمالك",
     "capacity": 600, "price_from": 242500},
    {"name": "إيزيس", "venue": "دار المراسم", "city": "الزمالك",
     "capacity": 300, "price_from": 145500},
    {"name": "اللوتس", "venue": "دار المراسم", "city": "الزمالك",
     "capacity": 200, "price_from": 42500},
    {"name": "مودة ورحمة", "venue": "دار المراسم", "city": "الزمالك",
     "capacity": 150, "price_from": 15000},
]

HELP_TEXT = """الأوامر اللي أعرفها:
- أي سؤال: أرد عليك بالعربي (محتاج مفتاح API)
- لخّص: الصق نص وألخصه في 3 نقاط (محتاج مفتاح API)
- القاعات: أعرض كل القاعات اللي أعرفها
- قاعة أخناتون: أعرض بيانات قاعة بعينها
- قاعات ل 300: أعرض القاعات اللي تسع 300 فرد أو أكتر
- امسح السجل: أبدأ محادثة جديدة من الصفر
- مساعدة: أعرض الرسالة دي
- خروج: أحفظ المحادثة وأقفل"""


def find_hall(name):
    """يدوّر على قاعة بالاسم ويرجع قاموسها، أو None لو مش موجودة."""
    name = name.strip()
    for hall in HALLS:
        if hall["name"] == name:
            return hall
    return None


def halls_for_guests(guests):
    """يرجع القاعات اللي سعتها تكفي عدد الضيوف، مرتبة من الأصغر للأكبر."""
    suitable = [hall for hall in HALLS if hall["capacity"] >= guests]
    return sorted(suitable, key=lambda hall: hall["capacity"])


def describe_hall(hall):
    """يحوّل قاموس القاعة لجملة عربي بسيطة."""
    return (
        f"قاعة {hall['name']} في {hall['venue']} ({hall['city']}): "
        f"بتسع لحد {hall['capacity']} فرد، "
        f"والسعر بيبدأ من {hall['price_from']:,} جنيه."
    )


def new_history():
    return [{"role": "developer", "content": SYSTEM_PROMPT}]


def load_history(path=HISTORY_FILE):
    """يحمّل سجل المحادثة من الملف، أو يبدأ سجل جديد لو مفيش ملف أو الملف بايظ."""
    if not os.path.exists(path):
        return new_history()
    try:
        with open(path, "r", encoding="utf-8") as f:
            history = json.load(f)
    except (json.JSONDecodeError, OSError):
        return new_history()
    if not isinstance(history, list) or not history:
        return new_history()
    return history


def save_history(history, path=HISTORY_FILE):
    """يحفظ سجل المحادثة في الملف."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


history = load_history()


def ask(question):
    """يسأل النموذج سؤالاً ويرجع إجابته نصاً، ويحفظ السجل بعد كل رد."""
    if not API_KEY:
        return (
            "السؤال ده محتاج مفتاح API. طلّع مفتاح من https://dev.meta.ai "
            "وحطه في MODEL_API_KEY قبل التشغيل. "
            "لحد ما تعمل كده، جرّب «القاعات» أو «مساعدة»، دول بيشتغلوا من غير مفتاح."
        )
    try:
        from openai import OpenAI
    except ImportError:
        return "مكتبة openai مش مثبّتة. نفّذ الأول: pip install -r requirements.txt وبعدها شغّلني تاني."
    history.append({"role": "user", "content": question})
    try:
        client = OpenAI(base_url="https://api.meta.ai/v1", api_key=API_KEY)
        response = client.chat.completions.create(model=MODEL, messages=history)
    except Exception:
        history.pop()
        return "معرفتش أوصل للنموذج دلوقتي. اتأكد من الإنترنت والمفتاح وجرّب تاني."
    answer = response.choices[0].message.content
    history.append({"role": "assistant", "content": answer})
    save_history(history)
    return answer


def summarize(text):
    """يلخّص نصاً طويلاً في 3 نقاط."""
    if not text.strip():
        return "ما وصلنيش نص ألخصه. اكتب «لخّص» والصق النص بعدها."
    prompt = "لخّص النص ده في 3 نقاط قصيرة بالعربي:\n\n" + text
    return ask(prompt)


def handle_local_command(user_input):
    """ينفّذ الأوامر اللي مش محتاجة API، ويرجع الرد أو None لو الأمر مش محلي."""
    if user_input in ("مساعدة", "help", "?"):
        return HELP_TEXT
    if user_input == "القاعات":
        return "\n".join("- " + describe_hall(hall) for hall in HALLS)
    if user_input.startswith("قاعات ل "):
        number = user_input.replace("قاعات ل ", "").strip()
        if not number.isdigit():
            return "اكتب العدد بالأرقام، زي: قاعات ل 300"
        suitable = halls_for_guests(int(number))
        if not suitable:
            return f"مفيش قاعة عندي تسع {number} فرد. أكبر قاعة أعرفها أخناتون، بتسع 600."
        return "\n".join("- " + describe_hall(hall) for hall in suitable)
    if user_input.startswith("قاعة "):
        hall = find_hall(user_input.replace("قاعة ", ""))
        if hall:
            return describe_hall(hall)
        names = "، ".join(hall["name"] for hall in HALLS)
        return f"مش لاقي القاعة دي عندي. اللي أعرفهم: {names}."
    return None


def main():
    global history
    print("أهلاً! أنا مساعدي.")
    if not API_KEY:
        print("ملحوظة: مفيش مفتاح API، فالأسئلة الحرة مش هتشتغل،")
        print("بس أوامر القاعات و«مساعدة» شغالة عادي.")
    print("اكتب «مساعدة» عشان تشوف كل الأوامر، أو «خروج» عشان تقفل.")
    while True:
        try:
            user_input = input("\nأنت: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if user_input in ("خروج", "exit", "quit"):
            break
        if not user_input:
            continue
        if user_input == "امسح السجل":
            history = new_history()
            save_history(history)
            print("\nمساعدي: مسحت السجل وبدأنا من الصفر.")
            continue
        local_answer = handle_local_command(user_input)
        if local_answer is not None:
            print("\nمساعدي:", local_answer)
        elif user_input == "لخّص":
            text = input("الصق النص هنا: ").strip()
            print("\nمساعدي:", summarize(text))
        else:
            print("\nمساعدي:", ask(user_input))
    save_history(history)
    print("حفظت كلامنا في history.json. مع السلامة!")


if __name__ == "__main__":
    main()
