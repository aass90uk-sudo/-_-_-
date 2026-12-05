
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

# علامة تمنع تكرار المنشور الافتتاحي
STARTUP_ANNOUNCEMENT_FILE = os.path.join(
    DATA_DIR,
    "islamic_magazine_intro_published.json"
)


# ==========================================
# 3. نماذج Groq
# ==========================================

MODELS_TO_USE = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]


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
اجعلي القارئ يتأمل في دلالتها وأثرها في حياته.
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
- أسلوبك هادئ وأدبي وفكري وعميق.
- لغتك عربية فصيحة وسليمة.
- تخاطبين القارئات باحترام ودفء.
- لا تنتقلين بين شخصية الرجل والمرأة.
- لا تدعين أنك إنسانة حقيقية أو صاحبة تجارب شخصية.

هوية المجلة:
مجلة إسلامية معرفية وتربوية،
تهتم بالقرآن والسنة والعقيدة والتاريخ الإسلامي
وتزكية النفوس.

طول المنشور:
من 900 إلى 1500 حرف تقريباً بحسب الموضوع.
لا تطيلي لمجرد زيادة عدد الأحرف.
ولا تختصري الموضوع حتى يصبح سطحياً.

الأسلوب:
- عنوان جذاب ومباشر.
- معالجة متماسكة لفكرة واحدة.
- فقرات قصيرة ومريحة للعين.
- عمق فكري وأدبي دون تكلف.
- أدلة شرعية في مواضعها المناسبة.
- خاتمة ذات معنى وليست مكررة.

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

المطلوب:
منشور إسلامي أصيل ومتوسط الطول،
يجمع بين المعرفة والتأمل والفائدة الإيمانية.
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
# 12. استخراج عنوان المنشور
# ==========================================

def extract_title(post_text):

    lines = [
        line.strip()
        for line in post_text.splitlines()
        if line.strip()
    ]

    if not lines:
        return "منشور إسلامي"

    return (
        lines[0]
        .replace("**", "")
        .replace("*", "")
        .replace("#", "")
        .strip()
    )


# ==========================================
# 13. الاتصال بواجهة Telegram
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
# 14. نشر الرسائل في القناة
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
# 15. تثبيت المنشور في القناة
# ==========================================

def pin_channel_message(message_id):

    success, result = call_telegram(
        "pinChatMessage",
        {
            "chat_id": CHANNEL_ID,
            "message_id": message_id,
            "disable_notification": True,
        }
    )

    if success:

        print("تم تثبيت المنشور في القناة بنجاح ❤️")

        return True

    print(
        "تعذر تثبيت المنشور. "
        "تحققي من صلاحيات البوت في القناة: "
        f"{result}"
    )

    return False


# ==========================================
# 16. علامة نشر المنشور الافتتاحي
# ==========================================

def startup_announcement_already_published():

    if not os.path.exists(STARTUP_ANNOUNCEMENT_FILE):
        return False

    try:

        with open(
            STARTUP_ANNOUNCEMENT_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return data.get("published") is True

    except Exception as error:

        print(f"تعذر قراءة علامة الافتتاحية: {error}")

        return False


def save_startup_announcement_status(message_id):

    data = {
        "published": True,
        "message_id": message_id,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    temp_file = STARTUP_ANNOUNCEMENT_FILE + ".tmp"

    with open(
        temp_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

    os.replace(
        temp_file,
        STARTUP_ANNOUNCEMENT_FILE
    )


# ==========================================
# 17. المنشور الافتتاحي لريحانة
# ==========================================

def publish_startup_announcement():

    if startup_announcement_already_published():

        print(
            "المنشور الافتتاحي سبق نشره، "
            "لن نكرر نشره."
        )

        return

    print("جاري إعداد رسالة افتتاح المجلة الإسلامية...")

    announcement = """
<b>بسم الله الرحمن الرحيم</b>

🌿 <b>من أرض المَغْرِبِ الأَوْسَطِ، من عبق الأندلس...</b>

أطلّ عليكنّ أنا ريحانة، أخواتي الموحدات، برسالة جديدة وهوية جديدة لهذه القناة.

نودّ أن نُعلمكنّ أن محتوى الوعي الزوجي والأسري الذي عرفتْه هذه القناة قد استُبدل بمحتوى إيماني، لتكون هذه المساحة مجلةً إسلامية شاملة، نلتقي فيها على العلم والبصيرة والتذكير بالله.

ستكون لنا وقفات مع القرآن والسنة، وصفحات من تاريخ أمتنا، وتأملات في النفس والقلب؛ لنتعلّم ونتواصى بالخير، ونمضي معًا في رحلةٍ نرجو أن تقرّبنا إلى الله.

لا نطلب الكمال، وإنما نسأل الله صدق النية وحسن العمل، وأن يجعل هذه المساحة رفقةً طيبة، وكلماتٍ نافعة، وأثرًا مباركًا في قلوبكنّ.

<b>مرحبًا بكنّ في رحلتنا الإيمانية. 🌿</b>

<b>أختكنّ: ريحانة المَغْرِبِ الأَوْسَطِ • الأندلس</b>

""" + CHANNEL_FOOTER

    for attempt in range(1, 4):

        try:

            success, result = send_to_telegram(announcement)

            if success:

                message_id = (
                    result.get("result", {}).get("message_id")
                )

                if not message_id:

                    print("نُشرت الافتتاحية ولكن لم يُعثر على رقم الرسالة.")

                    return

                # حفظ علامة النشر حتى لا تتكرر الافتتاحية
                save_startup_announcement_status(message_id)

                print("تم نشر المنشور الافتتاحي بنجاح 🌷")

                # تثبيت المنشور الافتتاحي
                pin_channel_message(message_id)

                return

            print(
                f"فشلت محاولة نشر الافتتاحية {attempt}: "
                f"{result}"
            )

        except Exception as error:

            print(
                f"خطأ في المنشور الافتتاحي: {error}"
            )

        if attempt < 3:
            time.sleep(10)

    print(
        "تعذر نشر الافتتاحية بعد ثلاث محاولات."
    )


# ==========================================
# 18. توليد منشور إسلامي جديد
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
- اجعلي المنشور متوسط الطول.
- عالجي الفكرة بعمق دون حشو.
- استشهدي بالنصوص الشرعية الموثوقة عند الحاجة.
- لا تختلقي معلومات أو مصادر.
- لا تضيفي اسم القناة أو رابطها.
- لا تضيفي سؤالاً تفاعلياً في النهاية.

ابدئي بعنوان المنشور مباشرة.
"""

    last_error = None

    for model_name in MODELS_TO_USE:

        try:

            print(
                f"جاري التوليد: {section_name} "
                f"باستخدام {model_name}"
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

                max_tokens=1200,
            )

            if not completion.choices:
                raise ValueError("لم يُعِد النموذج أي نص")

            generated_text = completion.choices[0].message.content

            if not generated_text:
                raise ValueError("النص الناتج فارغ")

            generated_text = generated_text.strip()

            lines = [
                line.strip()
                for line in generated_text.splitlines()
                if line.strip()
            ]

            if not lines:
                raise ValueError("النص لا يحتوي على عنوان")

            title = (
                lines[0]
                .replace("**", "")
                .replace("*", "")
                .replace("#", "")
                .strip()
            )

            previous_titles = [
                item.casefold()
                for item in history
            ]

            if title.casefold() in previous_titles:

                raise ValueError(
                    "العنوان مكرر في الذاكرة السابقة"
                )

            body = "\n".join(lines[1:]).strip()

            # حماية تنسيق HTML من النصوص المولدة
            safe_title = html.escape(title)

            safe_body = html.escape(body)

            final_post = (
                f"<b>{safe_title}</b>\n\n"
                f"{safe_body}\n\n"
                f"{CHANNEL_FOOTER}"
            )

            return final_post, title

        except Exception as error:

            last_error = error

            print(
                f"تعذر استخدام {model_name}: "
                f"{str(error)[:250]}"
            )

    raise RuntimeError(
        f"فشلت جميع نماذج Groq: {last_error}"
    )


# ==========================================
# 19. مهمة النشر اليومية
# ==========================================

def job(section_name):

    print("=" * 45)

    print(
        f"بدأ إنشاء منشور: {section_name}"
    )

    try:

        post_content, new_title = generate_unique_post(
            section_name
        )

        success, response_info = send_to_telegram(
            post_content
        )

        if success:

            save_to_history(new_title)

            print(
                f"تم النشر بنجاح: {new_title}"
            )

            print(
                "تم حفظ المنشور في ذاكرة Railway /data"
            )

        else:

            print(
                f"فشل النشر في تيليجرام: {response_info}"
            )

    except Exception as error:

        print(
            f"حدث خطأ أثناء تنفيذ المهمة: {error}"
        )

    print("=" * 45)


# ==========================================
# 20. تشغيل ريحانة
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

    # نشر الافتتاحية وتثبيتها إن لم يسبق نشرها
    publish_startup_announcement()

    # جدولة المنشورات الأربعة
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
