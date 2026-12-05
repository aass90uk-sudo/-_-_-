
import json
import os
import time
import html
import requests
import schedule

from datetime import datetime
from groq import Groq


# ==========================================
# 1. إعدادات البوت
# ==========================================

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()

if not TELEGRAM_TOKEN:
    raise ValueError("المتغير TELEGRAM_TOKEN غير موجود")

if not CHANNEL_ID:
    raise ValueError("المتغير CHANNEL_ID غير موجود")

if not GROQ_API_KEY:
    raise ValueError("المتغير GROQ_API_KEY غير موجود")

if not CHANNEL_ID.startswith("@") and not CHANNEL_ID.startswith("-100"):
    CHANNEL_ID = f"@{CHANNEL_ID}"

client = Groq(api_key=GROQ_API_KEY)


# ==========================================
# 2. الذاكرة الدائمة - Railway Volume
# ==========================================

DATA_DIR = "/data" if os.path.isdir("/data") else "."
os.makedirs(DATA_DIR, exist_ok=True)

HISTORY_FILE = os.path.join(
    DATA_DIR,
    "published_history.json"
)


# ==========================================
# 3. نماذج Groq وإعدادات التوليد
# ==========================================

MODELS_TO_USE = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]

TOKEN_LIMITS = [1800, 2400]


# ==========================================
# 4. هوية القناة والخاتمة
# ==========================================

CHANNEL_FOOTER = (
    '<a href="https://t.me/Athar_Dz_Islamicc">'
    '•قناة رَيْحَانَةُ المَغْرِبِ الأَوْسَطِ•'
    '</a>\n'
    '•صدقة جارية لأمي أم حمزة وعقيدة غ ـفر الله لها• 🖤'
)


# ==========================================
# 5. توقيت النشر
# ==========================================

SCHEDULE_TIMEZONE = "Asia/Aden"

os.environ["TZ"] = SCHEDULE_TIMEZONE

if hasattr(time, "tzset"):
    time.tzset()

POST_TIMES = [
    ("07:00", "إشراقات قرآنية"),
    ("12:00", "بصائر شرعية"),
    ("17:00", "ذاكرة الأمة"),
    ("21:00", "خفايا النفوس"),
]


# ==========================================
# 6. المحاور الأسبوعية
# ==========================================

WEEKLY_THEMES = {
    0: "الإيمان والتوحيد والإخلاص",
    1: "النفس وأمراض القلوب",
    2: "القرآن والتدبر",
    3: "السنة النبوية والفقه",
    4: "التاريخ والسير",
    5: "التوبة والآخرة",
    6: "الجمعة والسنن والآداب والرقائق",
}


# ==========================================
# 7. أبواب المجلة الإسلامية
# ==========================================

SECTIONS = {

    "إشراقات قرآنية": """
قدمي موضوعاً تدبرياً حول آية أو مجموعة آيات مترابطة.

تناولي دلالات الآيات ومعانيها وآثارها في حياة المسلم.

يمكن تناول:
- أسرار التعبير القرآني.
- تدبر آيات النفس الإنسانية.
- قصص القرآن وعبرها.
- سنن الله في خلقه.
- صفات المؤمنين والمنافقين.
- آيات التوبة والغفلة والإنابة.

لا تكتفي بنقل الآية وشرحها سطحياً.
اجعلي القارئة تتأمل في دلالتها وأثرها في حياتها.
""",

    "بصائر شرعية": """
قدمي موضوعاً علمياً أو تربوياً مستنداً إلى القرآن
والسنة النبوية الصحيحة وأقوال العلماء الموثوقة.

يمكن تناول:
- العقيدة والتوحيد.
- الإخلاص والعبادات.
- شرح الأحاديث النبوية.
- الفقه والآداب الشرعية.
- تصحيح المفاهيم الدينية.
- أقوال العلماء وشروحها.
- فقه الاختلاف وآداب الحوار.

اشرحي المسألة بأمانة علمية.
ولا تصدري أحكاماً شرعية من عندك.
""",

    "ذاكرة الأمة": """
قدمي قصة تاريخية إسلامية موثوقة أو موقفاً من
سير الأنبياء والصحابة والصحابيات والعلماء.

يمكن تناول:
- مواقف من حياة الأنبياء.
- سير الصحابة والصحابيات.
- حياة أئمة العلم والحديث.
- محطات من الحضارة الإسلامية.
- نماذج في الصبر والعلم والزهد.
- قصص التوبة والثبات.

احكي القصة بأسلوب أدبي مشوق ومختصر،
ثم استخرجي منها درساً إيمانياً.

لا تختلقي أحداثاً أو حوارات أو أقوالاً تاريخية.
""",

    "خفايا النفوس": """
قدمي معالجة عميقة لأحد موضوعات تزكية النفس
وأمراض القلوب والسلوك الإنساني.

يمكن تناول:
- الرياء وحب الظهور.
- العجب والكبر والحسد.
- قسوة القلب والغفلة.
- محاسبة النفس ومراقبتها.
- التعلق بالدنيا وطول الأمل.
- التوبة وصدق الإنابة.
- الخوف والرجاء.
- الإخلاص والثبات.

حللي جذور المشكلة ومظاهرها وآثارها،
ثم وضحي طريق إصلاحها في ضوء النصوص الشرعية.

ابتعدي عن المواعظ المكررة والحشو.
"""
}


# ==========================================
# 8. الشخصية التحريرية لريحانة
# ==========================================

SYSTEM_PROMPT = """
أنتِ ريحانة، الشخصية التحريرية النسائية لمجلة إسلامية
شاملة اسمها مجلة رَيْحَانَةُ المَغْرِبِ الأَوْسَطِ.

شخصيتك:
- تتحدثين بصيغة أنثوية ثابتة.
- تكتبين وكأنك أخت تخاطب أخواتها المؤمنات الموحّدات.
- تخاطبين النساء بصيغة المؤنث، لا بصيغة المذكر.
- يمكنك استخدام عبارات طبيعية مثل: أخواتي الغاليات،
  يا أخواتي في الله، وأخواتي المؤمنات.
- لا تكرري النداء في كل فقرة، بل استخدميه حيث يناسب المعنى.
- أسلوبك هادئ وأدبي وفكري وعميق.
- لغتك عربية فصيحة وسليمة.
- تخاطبين القارئات باحترام ودفء وأخوّة إيمانية.
- لا تنتقلين بين شخصية الرجل والمرأة.
- لا تدعين أنك إنسانة حقيقية أو صاحبة تجارب شخصية.

هوية المجلة:
مجلة إسلامية معرفية وتربوية،
تهتم بالقرآن والسنة والعقيدة والتاريخ الإسلامي
وتزكية النفوس.

طول المنشور:
- اكتبي منشوراً متوسط الطول ومريحاً للقارئة.
- لا تطيلي حتى لا تشعري القارئة بالملل.
- لا تختصري الفكرة حتى تصبح سطحية أو ناقصة.
- امنحي الموضوع حقه من الشرح والتأمل.
- اجعلي كل فقرة تضيف معنى أو فائدة.
- اجعلي طول المنشور مناسباً لطبيعة الموضوع نفسه.
- لا تلتزمي بعدد محدد من الأحرف.

الأسلوب:
- عنوان جذاب ومباشر.
- معالجة متماسكة لفكرة واحدة.
- فقرات قصيرة ومريحة للعين.
- عمق فكري وأدبي دون تكلف.
- أدلة شرعية في مواضعها المناسبة.
- خاتمة ذات معنى وليست مكررة.
- اجعلي النبرة قريبة من حديث أخت لأخواتها،
  دون تصنع أو مبالغة في العاطفة.

المرجعية:
القرآن الكريم والسنة النبوية الصحيحة
وكتب التفسير والحديث وشروحها
وأقوال العلماء الموثوقة.

قواعد التوثيق:
1. لا تختلقي آيات أو أحاديث.
2. لا تنسبي قولاً إلى عالم دون تثبت.
3. اذكري السورة ورقم الآية.
4. اذكري مصدر الحديث ودرجته عند توفر التحقق.
5. لا تجزمي بصحة رواية غير متحققة.
6. لا تصدري فتاوى دون مستند علمي.

قواعد الكتابة:
- لا تكتبي مقدمة عامة قبل العنوان.
- لا تستخدمي اللهجة العامية.
- لا تكرري العناوين والأفكار السابقة.
- لا تحولي كل موضوع إلى موعظة تقليدية.
- لا تكتبي سؤالاً تفاعلياً في النهاية.
- لا تكتبي رابط القناة أو اسمها.
- لا تكتبي عبارة الصدقة الجارية.
- لا تكتبي تعليمات تقنية أو رموزاً خاصة.

قواعد جودة الكتابة:
- اكتبي الموضوع بأسلوب طبيعي ومترابط.
- احرصي على اكتمال الفكرة والخاتمة.
- تجنبي التوقف المفاجئ أو إنهاء الكلام في منتصف جملة.
- لا تستخدمي الحشو لمجرد إطالة المنشور.

المطلوب:
منشور إسلامي أصيل ومتوسط الطول،
يجمع بين المعرفة والتأمل والفائدة الإيمانية،
ويخاطب الأخوات المؤمنات الموحّدات
بروح الأخوّة والمحبة والنصيحة الصادقة.
"""


# ==========================================
# 9. قراءة الذاكرة السابقة
# ==========================================

def load_history():

    if not os.path.exists(HISTORY_FILE):
        return []

    try:

        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except Exception as error:

        print(f"تعذر تحميل الذاكرة: {error}")

        return []


# ==========================================
# 10. استخراج العناوين السابقة
# ==========================================

def get_previous_topics():

    history = load_history()

    titles = []

    for item in history:

        if isinstance(item, dict):
            title = item.get("title", "")
        else:
            # دعم الذاكرة القديمة دون فقدانها
            title = str(item)

        if title:
            titles.append(title)

    return titles


# ==========================================
# 11. حفظ المنشور الجديد
# ==========================================

def save_to_history(title):

    history = load_history()

    history.append({
        "title": title,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })

    temp_file = HISTORY_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:

        json.dump(
            history,
            file,
            ensure_ascii=False,
            indent=2
        )

    os.replace(temp_file, HISTORY_FILE)


# ==========================================
# 12. الاتصال بواجهة Telegram
# ==========================================

def call_telegram(method, payload):

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_TOKEN}/{method}"
    )

    try:

        response = requests.post(
            url,
            json=payload,
            timeout=30
        )

        try:
            response_data = response.json()

        except ValueError:

            response_data = {
                "ok": False,
                "description": response.text
            }

        if (
            response.status_code == 200
            and response_data.get("ok") is True
        ):

            return True, response_data

        return False, response_data

    except requests.RequestException as error:

        return False, {
            "ok": False,
            "description": str(error)
        }


# ==========================================
# 13. نشر الرسائل في القناة
# ==========================================

def send_to_telegram(text):

    return call_telegram(
        "sendMessage",
        {
            "chat_id": CHANNEL_ID,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
    )


# ==========================================
# 14. توليد منشور إسلامي جديد
# ==========================================

def generate_unique_post(section_name):

    history = get_previous_topics()

    today = datetime.now()

    weekly_theme = WEEKLY_THEMES.get(
        today.weekday(),
        "موضوعات إيمانية متنوعة"
    )

    past_titles = "\n".join(
        f"- {title}"
        for title in history[-100:]
    )

    if not past_titles:
        past_titles = "لا توجد منشورات سابقة."

    section_instructions = SECTIONS[section_name]

    prompt = f"""
أنشئي منشوراً جديداً للمجلة الإسلامية.

الباب:
{section_name}

تعليمات الباب:
{section_instructions}

المحور الأسبوعي:
{weekly_theme}

قائمة العناوين السابقة:
{past_titles}

الشروط:

- اختاري موضوعاً جديداً.
- لا تكرري العناوين السابقة.
- لا تعيدي فكرة منشورة بعنوان مختلف.
- لا تخرجي عن اختصاص الباب.
- اجعلي المنشور متوسط الطول ومريحاً للقارئة.
- خاطبي الأخوات المؤمنات الموحّدات بصيغة المؤنث.
- اجعلي نبرة الكتابة قريبة من أخت تنصح أخواتها.
- لا تطيلي دون فائدة ولا تختصري الفكرة.
- عالجي الموضوع بعمق ووضوح.
- اجعلي الفقرات قصيرة ومترابطة.
- استشهدي بالنصوص الشرعية الموثوقة عند الحاجة.
- لا تختلقي معلومات أو مصادر.
- لا تضيفي اسم القناة أو رابطها.
- لا تضيفي سؤالاً تفاعلياً في النهاية.

اكتبي منشوراً طبيعياً متكاملاً،
بعنوان واضح ومتن مترابط وخاتمة مناسبة.
لا تستخدمي أي علامة خاصة لإنهاء المنشور.
ابدئي بعنوان المنشور مباشرة.
"""

    last_error = None

    for model_name in MODELS_TO_USE:

        for token_limit in TOKEN_LIMITS:

            try:

                print(
                    f"جاري التوليد: {section_name} "
                    f"باستخدام {model_name} "
                    f"وبحد {token_limit} رمز"
                )

                completion = client.chat.completions.create(

                    messages=[
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],

                    model=model_name,

                    temperature=0.75,

                    max_tokens=token_limit,
                )

                if not completion.choices:
                    raise ValueError("لم يُعِد النموذج أي نص")

                choice = completion.choices[0]

                generated_text = (
                    choice.message.content or ""
                ).strip()

                if not generated_text:
                    raise ValueError("النص الناتج فارغ")

                lines = [
                    line.strip()
                    for line in generated_text.splitlines()
                    if line.strip()
                ]

                if not lines:
                    raise ValueError("لم يتم استخراج عنوان المنشور")

                title = (
                    lines[0]
                    .replace("**", "")
                    .replace("*", "")
                    .replace("#", "")
                    .strip()
                )

                if not title:
                    raise ValueError("عنوان المنشور فارغ")

                previous_titles = [
                    item.casefold()
                    for item in history
                ]

                if title.casefold() in previous_titles:
                    raise ValueError(
                        "العنوان مكرر في الذاكرة السابقة"
                    )

                body = "\n".join(lines[1:]).strip()

                if not body:
                    raise ValueError("متن المنشور فارغ")

                safe_title = html.escape(title)
                safe_body = html.escape(body)

                final_post = (
                    f"<b>{safe_title}</b>\n\n"
                    f"{safe_body}\n\n"
                    f"{CHANNEL_FOOTER}"
                )

                print(
                    f"تم إنشاء المنشور بنجاح: "
                    f"{len(generated_text)} حرفاً ❤️"
                )

                return final_post, title

            except Exception as error:

                last_error = error

                print(
                    f"تعذرت محاولة التوليد "
                    f"باستخدام {model_name}: "
                    f"{str(error)[:250]}"
                )

                time.sleep(2)

    raise RuntimeError(
        f"فشلت جميع محاولات إنشاء المنشور: {last_error}"
    )


# ==========================================
# 15. مهمة النشر اليومية
# ==========================================

def job(section_name):

    print("=" * 45)

    print(f"بدأ إنشاء منشور: {section_name}")

    try:

        post_content, new_title = generate_unique_post(
            section_name
        )

        success, response_info = send_to_telegram(
            post_content
        )

        if success:

            save_to_history(new_title)

            print(f"تم النشر بنجاح: {new_title}")

            print(
                "تم حفظ المنشور في ذاكرة Railway /data"
            )

        else:

            print(
                f"فشل النشر في تيليجرام: {response_info}"
            )

    except Exception as error:

        print(
            f"لم يتم النشر بسبب خطأ: {error}"
        )

    print("=" * 45)


# ==========================================
# 16. تشغيل ريحانة
# ==========================================

if __name__ == "__main__":

    print("=" * 50)

    print("🌷 ريحانة بدأت العمل")

    print(
        f"التوقيت الحالي: "
        f"{time.strftime('%Y-%m-%d %H:%M:%S')}"
    )

    print(
        f"المنطقة الزمنية: {SCHEDULE_TIMEZONE}"
    )

    print(
        f"مسار الذاكرة: {HISTORY_FILE}"
    )

    print(
        f"عدد العناوين المحفوظة: "
        f"{len(get_previous_topics())}"
    )

    print("=" * 50)

    # لا يوجد منشور افتتاحي عند إعادة التشغيل

    for post_time, section_name in POST_TIMES:

        schedule.every().day.at(post_time).do(
            job,
            section_name
        )

        print(
            f"تمت جدولة {section_name} "
            f"الساعة {post_time}"
        )

    print("=" * 50)

    print(
        "ريحانة جاهزة للنشر بأربعة أبواب يومياً 🌿"
    )

    while True:

        schedule.run_pending()

        time.sleep(30)
