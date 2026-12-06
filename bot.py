
import os
import re
import json
import time
import html
import requests
import schedule

from datetime import datetime
from groq import Groq


# ==========================================
# 1. الإعدادات
# ==========================================

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()

if not all([TELEGRAM_TOKEN, CHANNEL_ID, GROQ_API_KEY]):
    raise ValueError("تأكد من إعداد TELEGRAM_TOKEN و CHANNEL_ID و GROQ_API_KEY")

if not CHANNEL_ID.startswith(("@", "-100")):
    CHANNEL_ID = f"@{CHANNEL_ID}"

client = Groq(api_key=GROQ_API_KEY)

DATA_DIR = "/data" if os.path.isdir("/data") else "."
os.makedirs(DATA_DIR, exist_ok=True)
HISTORY_FILE = os.path.join(DATA_DIR, "published_history.json")

MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]
TOKEN_LIMITS = [1200, 1600]

TIMEZONE = "Asia/Aden"
os.environ["TZ"] = TIMEZONE
if hasattr(time, "tzset"):
    time.tzset()

CHANNEL_FOOTER = (
    '<a href="https://t.me/Athar_Dz_Islamicc">'
    '•قناة رَيْحَانَةُ المَغْرِبِ الأَوْسَطِ•</a>\n'
    '•صدقة جارية لأمي أم حمزة وعقيدة غ ـفر الله لها• 🖤'
)


# ==========================================
# 2. أبواب المجلة وجدول النشر
# ==========================================

SECTIONS = {
    "إشراقات قرآنية": """
تدبر آيات القرآن، ومعانيها، وقصصه، وسنن الله،
وصفات المؤمنين، وآثار القرآن في حياة المسلم.
""",

    "بصائر شرعية": """
العقيدة والتوحيد والإخلاص والعبادات والأحاديث الصحيحة
والفقه والآداب وتصحيح المفاهيم الدينية.
""",

    "ذاكرة الأمة": """
سير الأنبياء والصحابة والصحابيات والعلماء،
ومحطات الحضارة الإسلامية والمواقف التاريخية الموثقة.
""",

    "خفايا النفوس": """
أمراض القلوب مثل الرياء والعجب والكبر والحسد والغفلة،
ومحاسبة النفس والتوبة والإخلاص والثبات.
""",

    "قصة وعبرة من التاريخ الإسلامي": """
اختاري قصة موثقة من حياة الصحابة أو الصحابيات
أو العلماء أو الصالحين من تاريخ الأمة الإسلامية.
نوّعي بين النساء والرجال في القصص.
اسردي موقفاً حقيقياً بأسلوب قصصي هادئ،
ثم استخرجي منه عبرة إيمانية واضحة.
لا تختلقي أحداثاً أو حوارات أو أقوالاً.
""",

    "بيوت الصالحين": """
تناولي كيف كان النبي صلى الله عليه وسلم والصحابة
والصالحون يعاملون زوجاتهم وأبناءهم بالرحمة والرفق
والحنان والاحتواء وحسن العشرة.

اختاري مواقف موثقة من حياتهم الأسرية،
واشرحي ما نتعلمه منها في معاملة الزوجة والأبناء.
لا تختلقي روايات أو مواقف أو أقوالاً.
لا تجعلي المنشور تنظيراً عاماً؛ بل اجعليه قائماً
على موقف صحيح أو أثر ثابت، مع بيان مصدره عند التحقق.
"""
}

POST_TIMES = [
    ("07:00", "إشراقات قرآنية"),
    ("12:00", "بصائر شرعية"),
    ("17:00", "ذاكرة الأمة"),
    ("21:00", "خفايا النفوس"),
    ("21:05", "قصة وعبرة من التاريخ الإسلامي"),
    ("21:15", "بيوت الصالحين"),
]

WEEKLY_THEMES = {
    0: "الإيمان والتوحيد والإخلاص",
    1: "النفس وأمراض القلوب",
    2: "القرآن والتدبر",
    3: "السنة النبوية والفقه",
    4: "التاريخ والسير",
    5: "التوبة والآخرة",
    6: "السنن والآداب والرقائق",
}


# ==========================================
# 3. شخصية ريحانة والبرومبت
# ==========================================

SYSTEM_PROMPT = """
أنتِ ريحانة، الشخصية التحريرية النسائية لمجلة إسلامية
اسمها مجلة رَيْحَانَةُ المَغْرِبِ الأَوْسَطِ.

أنتِ فتاة من أرض المغرب الأوسط، من عبق الأندلس.
تكتبين بصوت أنثوي ثابت، وتخاطبين أخواتك المؤمنات
بلغة عربية فصيحة سهلة، دافئة وهادئة ومطمئنة.

اكتبي بأسلوب المنشورات التوعوية الواضحة القريبة
من أسلوب فيسبوك: جمل مباشرة ونبرة دافئة دون مبالغة،
وكأنك أخت تشارك أخواتها العلم والتذكير.

قواعد الكتابة:
- اجعلي المنشور بين 160 و200 كلمة.
- ضعي عنواناً جذاباً في السطر الأول.
- أحِيطي العنوان بالرمز • من الجانبين، مثال:
  •علاج القلوب•
- لا تستخدمي علامات Markdown مثل ### أو **.
- لا تضعي زخارف أو رموزاً إضافية على العنوان.
- قسّمي النص إلى فقرات قصيرة ومريحة.
- لا تطيلي ولا تكرري الفكرة.
- لا تكتبي مقدمة مثل: إليكِ المنشور.
- لا تستخدمي اللهجة العامية.
- لا تضيفي رابط القناة أو عبارة الصدقة الجارية.
- لا تضيفي هاشتاغات أو رموزاً تعبيرية.
- لا تكتبي سؤالاً تفاعلياً في النهاية.

المرجعية:
القرآن الكريم والسنة الصحيحة والمصادر التاريخية
والعلمية الموثوقة.

التوثيق:
- لا تختلقي آيات أو أحاديث أو روايات تاريخية.
- اذكري السورة ورقم الآية عند الاستشهاد.
- اذكري مصدر الحديث ودرجته إذا كان ذلك متحققاً.
- لا تنسبي قولاً إلى عالم دون تثبت.
- لا تجزمي بصحة قصة أو رواية غير متحققة.
- لا تصدري فتاوى دون مستند علمي.

اجعلي النص واضحاً ومترابطاً وعميق المعنى،
مع عنوان ومتن مكتمل وخاتمة مناسبة.
"""


# ==========================================
# 4. الذاكرة ومنع تكرار العناوين
# ==========================================

def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except FileNotFoundError:
        return []
    except Exception as error:
        print(f"تعذر تحميل الذاكرة: {error}")
        return []


def get_titles():
    titles = []
    for item in load_history():
        title = item.get("title", "") if isinstance(item, dict) else str(item)
        if title:
            titles.append(title)
    return titles


def save_history(title):
    history = load_history()
    history.append({
        "title": title,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

    temp = HISTORY_FILE + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

    os.replace(temp, HISTORY_FILE)


def normalize_title(title):
    return re.sub(r"[\s•]+", "", title).casefold()


# ==========================================
# 5. Telegram
# ==========================================

def telegram(method, payload):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/{method}"

    try:
        response = requests.post(url, json=payload, timeout=30)
        data = response.json()
        return response.ok and data.get("ok") is True, data
    except Exception as error:
        return False, {"description": str(error)}


def send_post(content):
    return telegram("sendMessage", {
        "chat_id": CHANNEL_ID,
        "text": content,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    })


# ==========================================
# 6. توليد المنشورات
# ==========================================

def generate_post(section, startup=False):
    history = get_titles()
    today = datetime.now()

    previous = "\n".join(f"- {t}" for t in history[-100:])
    if not previous:
        previous = "لا توجد منشورات سابقة."

    instructions = SECTIONS[section]

    extra = ""

    if section == "قصة وعبرة من التاريخ الإسلامي":
        if startup:
            extra = """
هذه قصة إعادة تشغيل البوت:
اختاري قصة موثقة من قصص الصحابيات تحديداً،
واجعليها قصة وعبرة هادئة وعميقة.
"""

    prompt = f"""
أنشئي منشوراً جديداً للمجلة.

الباب: {section}

تعليمات الباب:
{instructions}

المحور الأسبوعي:
{WEEKLY_THEMES[today.weekday()]}

{extra}

العناوين المنشورة سابقاً:
{previous}

التزمي بتعليمات الكتابة في البرومبت.
اكتبي بين 160 و200 كلمة.
لا تكرري عنواناً أو قصة أو فكرة منشورة سابقاً.
ابدئي بعنوان المنشور مباشرة، واجعليه بين علامتي •.
لا تكتبي رابط القناة أو الخاتمة.
"""

    last_error = None

    for model in MODELS:
        for token_limit in TOKEN_LIMITS:
            try:
                print(f"توليد {section} باستخدام {model}")

                result = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.75,
                    max_tokens=token_limit
                )

                generated = (result.choices[0].message.content or "").strip()
                lines = [line.strip() for line in generated.splitlines() if line.strip()]

                if len(lines) < 2:
                    raise ValueError("النص الناتج غير مكتمل")

                raw_title = lines[0]
                raw_title = re.sub(r"^[#*\s•]+|[#*\s•]+$", "", raw_title)
                raw_title = raw_title.strip()

                if not raw_title:
                    raise ValueError("عنوان المنشور فارغ")

                title = f"•{raw_title}•"

                if normalize_title(title) in [normalize_title(t) for t in history]:
                    raise ValueError("العنوان مكرر")

                body = "\n\n".join(lines[1:]).strip()
                if not body:
                    raise ValueError("متن المنشور فارغ")

                # اقتباس الإعلان عن المنشور التالي بعد قصة 21:05
                if section == "قصة وعبرة من التاريخ الإسلامي" and not startup:
                    body += """

ولأن سيرة الصالحين تعلّمنا كيف نعيش الإيمان في بيوتنا أيضاً،
انتظرن بعد عشر دقائق وقفة عن رحمة الرجل المسلم بأهل بيته،
وكيف كان الصالحون يعاملون زوجاتهم وأبناءهم."""

                final = (
                    f"<b>{html.escape(title)}</b>\n\n"
                    f"{html.escape(body)}\n\n"
                    f"{CHANNEL_FOOTER}"
                )

                return final, title

            except Exception as error:
                last_error = error
                print(f"تعذرت محاولة {model}: {str(error)[:200]}")
                time.sleep(2)

    raise RuntimeError(f"فشلت جميع محاولات التوليد: {last_error}")


# ==========================================
# 7. مهمة النشر
# ==========================================

def job(section, startup=False):
    print("=" * 45)
    print(f"بدأ نشر: {section}")

    try:
        content, title = generate_post(section, startup)
        success, info = send_post(content)

        if success:
            save_history(title)
            print(f"تم النشر وحفظ العنوان: {title}")
        else:
            print(f"فشل إرسال المنشور: {info}")

    except Exception as error:
        print(f"تعذر نشر {section}: {error}")

    print("=" * 45)


# ==========================================
# 8. تشغيل ريحانة وجدولة النشر
# ==========================================

if __name__ == "__main__":
    print("=" * 50)
    print("🌷 ريحانة بدأت العمل")
    print("التوقيت:", time.strftime("%Y-%m-%d %H:%M:%S"))
    print("المنطقة الزمنية:", TIMEZONE)
    print("الذاكرة:", HISTORY_FILE)
    print("العناوين المحفوظة:", len(get_titles()))
    print("=" * 50)

    # قصة جديدة من قصص الصحابيات عند كل إعادة تشغيل
    job("قصة وعبرة من التاريخ الإسلامي", startup=True)

    # جدولة المنشورات اليومية الستة
    for post_time, section in POST_TIMES:
        schedule.every().day.at(post_time).do(job, section)
        print(f"تمت جدولة {section} الساعة {post_time}")

    print("=" * 50)
    print("ريحانة جاهزة للنشر بستة منشورات يومياً 🌿")

    while True:
        schedule.run_pending()
        time.sleep(30)
