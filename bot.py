import json
import os
import time

import requests
import schedule
from groq import Groq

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

DATA_DIR = "/data" if os.path.exists("/data") else "."
HISTORY_FILE = os.path.join(DATA_DIR, "published_history.json")

MODELS_TO_USE = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]

SCHEDULE_TIMEZONE = "Asia/Aden"
os.environ["TZ"] = SCHEDULE_TIMEZONE
if hasattr(time, "tzset"):
    time.tzset()

# مواعيد النشر اليومية: الأبواب الأربعة القديمة + بابان جديدان
POST_TIMES = [
    "09:00",
    "13:00",
    "17:00",
    "21:00",  # باب «قصة وعبرة»
    "21:10",  # باب «من هدي الصالحين في معاملة أهل البيت»
]

CHANNEL_URL = "https://t.me/Athar_Dz_Islamicc"
CHANNEL_NAME = "•رَيْحَانَةُ المَغْرِبِ الأَوْسَطِ•"

# الخاتمة الثابتة لجميع المنشورات (HTML: رابط أزرق قابل للنقر)
CHANNEL_FOOTER = (
    f'<a href="{CHANNEL_URL}">{CHANNEL_NAME}</a>\n'
    "«صـدقۃ جـاريۃ لأمي جنتي أم حمزة وعقيدة\n"
    "غ ـفر الله لها»🦋☝🏻🖤"
)

# الاقتباس التمهيدي في نهاية منشور القصة قبل الخاتمة
NEXT_POST_TEASER = (
    "وبعد عشر دقائق، نلتقي مع وقفة من هدي النبي ﷺ والصالحين، "
    "نتأمل فيها كيف كانت الرحمة والمودة حاضرتين في بيوتهم، "
    "وكيف كان الرجل المسلم يحسن معاملة زوجته وأبنائه."
)

# الأبواب: الأربعة القديمة كما هي + البابان الجديدان
SECTIONS = {
    "09:00": {
        "prompt": """
أنت كاتب محتوى متخصص في الوعي الزوجي، الصحة النفسية والجسدية في الزواج، والعلاقات الأسرية.
اكتب منشوراً لقناة تيليجرام باللهجة السعودية أو الخليجية البيضاء، بأسلوب راقٍ ومحافظ وعلمي ودافئ.
التزم بهذا الهيكل:
1. في السطر الأول اكتب عنواناً جذاباً ومباشراً يلامس مشكلة حقيقية بين الزوجين، بين هذين الرمزين بهذا الشكل فقط: •عنوان المنشور•
2. اكسر مفهوماً خاطئاً شائعاً بين الأزواج بأسلوب لطيف.
3. قدم تفسيراً نفسياً أو علمياً مبسطاً بلغة محترمة وواضحة.
4. اكتب الحل الذهبي في سطرين بأسلوب دافئ وحنون.
ثم اكتب هذا الرمز في سطر منفصل تماماً:
[FOOTER]
5. بعد الرمز مباشرة، اكتب سؤالاً تفاعلياً قصيراً يفتح باب التفكير أو النقاش.
الشروط:
- طول المنشور من 160 إلى 200 كلمة.
- لا تكتب أي مقدمة قبل العنوان.
- لا تستخدم علامات Markdown مثل ### أو **، ولا زخارف أو رموزاً إضافية على العناوين.
- اجعل الموضوع والفكرة والزاوية مختلفة عن العناوين السابقة.
- استخدم فقرات قصيرة ومريحة للعين.
- تجنب اللغة الأكاديمية الجافة.
- تجنب أي ألفاظ خادشة للحياء.
- لا تكرر نفس الفكرة أو العنوان السابق.
""",
        "user_prompt": "ابتكر أول منشور نفسي أو زوجي عميق ومؤثر للقناة، واكتبه الآن.",
    },
    "13:00": {"prompt": "SAME_AS_09:00"},
    "17:00": {"prompt": "SAME_AS_09:00"},
    "21:00": {
        "prompt": """
أنتِ «ريحانة»، فتاة من أرض المَغْرِبِ الأَوْسَطِ • الأندلس، صاحبة قناة «رَيْحَانَةُ المَغْرِبِ الأَوْسَطِ».
شخصيتك التحريرية ثابتة: هادئة، دافئة، مطمئنة، تتحدثين بالعربية الفصحى السهلة، وتخاطبين المتابعات بـ«أخواتي» بلغة قريبة من المنشورات التوعوية في فيسبوك: جمل واضحة ومباشرة، دون مبالغة أو تكلف.
مهمتك الآن كتابة منشور لباب «قصة وعبرة».
محتوى الباب:
- قصص موثوقة من التاريخ الإسلامي: قصص الصحابيات والصحابة، مواقف من حياة النساء والرجال الصالحين، قصص العلماء والعبّاد، مواقف الصبر والثبات والتوبة والإخلاص.
- القصة يجب أن تحمل عبرة إيمانية وتربوية واضحة.
شروط صارمة:
- لا تختلقي أحداثاً أو حوارات أو أقوالاً، ولا تنسبي شيئاً إلى الشخصيات التاريخية إلا بما ثبت.
- اعتمدي على قصص مشهورة موثوقة، وإن ذكرتِ قولاً فاجعله بمعناه العام دون اقتباس حرفي مفبرك.
التزم بهذا الهيكل:
1. في السطر الأول اكتبي عنواناً جذاباً بين هذين الرمزين بهذا الشكل فقط: •عنوان القصة•
2. اكتبي القصة بفقرات قصيرة ومريحة، وجمل واضحة ومباشرة دون حشو أو تكرار.
3. في نهاية القصة اكتبي العبرة أو الدرس المستفاد في سطرين أو ثلاثة.
4. ثم اكتبي هذا الرمز في سطر منفصل تماماً:
[TEASER]
5. ثم اكتبي هذا الرمز في سطر منفصل تماماً بعده:
[FOOTER]
الشروط العامة:
- طول المنشور من 160 إلى 200 كلمة.
- لا تستخدمي علامات Markdown مثل ### أو **، ولا زخارف أو رموزاً إضافية على العناوين.
- لا تكتب أي مقدمة مثل «إليك المنشور».
- اجعلي الموضوع والفكرة والزاوية مختلفين تماماً عن العناوين السابقة.
""",
        "user_prompt": "اكتبي منشور باب «قصة وعبرة» الآن.",
    },
    "21:10": {
        "prompt": """
أنتِ «ريحانة»، فتاة من أرض المَغْرِبِ الأَوْسَطِ • الأندلس، صاحبة قناة «رَيْحَانَةُ المَغْرِبِ الأَوْسَطِ».
شخصيتك التحريرية ثابتة: هادئة، دافئة، مطمئنة، تتحدثين بالعربية الفصحى السهلة، وتخاطبين المتابعات بـ«أخواتي» بلغة قريبة من المنشورات التوعوية في فيسبوك: جمل واضحة ومباشرة، دون مبالغة أو تكلف.
مهمتك الآن كتابة منشور لباب «من هدي الصالحين في معاملة أهل البيت».
محتوى الباب:
- كيف كان النبي ﷺ يعامل زوجاته بالرحمة والمودة والرفق.
- كيف كان الصحابة يعاملون زوجاتهم وأبناءهم.
- حنان الرجل المسلم على زوجته واحتواؤه لها.
- رحمة الأب بأبنائه واهتمامه بمشاعرهم.
- مواقف من حياة الصالحين والعلماء في حسن العشرة.
- مشاركة الرجل لأهل بيته والرفق بهم وتقديرهم.
شروط صارمة:
- اجعلي المنشور قائماً على مواقف وأحاديث صحيحة أو آثار موثوقة، بمعناها العام دون اقتباس حرفي مفبرك، ولا تختلقي أي روايات.
- إذا لم تكوني متأكدة من النص فاذكري المعنى العام للسنة دون ذكر مصدر محدد.
التزم بهذا الهيكل:
1. في السطر الأول اكتبي عنواناً جذاباً بين هذين الرمزين بهذا الشكل فقط: •عنوان الوقفة•
2. اكتبي الموقف أو الأثر بفقرات قصيرة ومريحة، وجمل واضحة ومباشرة دون حشو أو تكرار.
3. في نهاية المنشور اكتبي الفائدة العملية للأسرة المسلمة في سطرين أو ثلاثة.
4. ثم اكتبي هذا الرمز في سطر منفصل تماماً:
[FOOTER]
الشروط العامة:
- طول المنشور من 160 إلى 200 كلمة.
- لا تستخدمي علامات Markdown مثل ### أو **، ولا زخارف أو رموزاً إضافية على العناوين.
- لا تكتب أي مقدمة مثل «إليك المنشور».
- اجعلي الموضوع والفكرة والزاوية مختلفين تماماً عن العناوين السابقة.
""",
        "user_prompt": "اكتبي منشور باب «من هدي الصالحين في معاملة أهل البيت» الآن.",
    },
}

# أبواب الساعات القديمة تشترك في نفس التعليمات
SECTIONS["13:00"]["prompt"] = SECTIONS["09:00"]["prompt"]
SECTIONS["17:00"]["prompt"] = SECTIONS["09:00"]["prompt"]


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except Exception as error:
        print(f"تعذر تحميل الذاكرة السابقة: {error}")
        return []


def save_to_history(title):
    history = load_history()
    history.append(title)
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, ensure_ascii=False, indent=2)


def clean_generated_text(post_text):
    lines = post_text.strip().splitlines()
    if not lines:
        return ""

    title = lines[0].replace("*", "").replace("•", "").strip()
    lines[0] = f"•{title}•"
    return "\n".join(lines).replace("**", "").replace("*", "")


def extract_title(post_text):
    first_line = post_text.splitlines()[0] if post_text.splitlines() else "بدون عنوان"
    return first_line.replace("•", "").replace("*", "").strip()


def build_unique_prompt(section, history):
    past_titles = "\n".join(f"- {title}" for title in history) if history else ""
    if history:
        return (
            f"{section['user_prompt']}\n"
            "هذه قائمة بالعناوين التي تم نشرها سابقاً:\n"
            f"{past_titles}\n"
            "ممنوع تكرار هذه العناوين أو الاقتراب من نفس أفكارها.\n"
        )
    return f"{section['user_prompt']}\nابدئي الآن.\n"


def generate_unique_post(section):
    history = load_history()
    last_error = None
    for model_name in MODELS_TO_USE:
        try:
            print(f"جاري التوليد باستخدام النموذج: {model_name}")
            completion = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": section["prompt"]},
                    {"role": "user", "content": build_unique_prompt(section, history)},
                ],
                model=model_name,
                temperature=0.9,
            )

            if not completion.choices:
                raise ValueError("لم يعُد النموذج أي نص")

            generated_text = completion.choices[0].message.content
            if not generated_text:
                raise ValueError("النص الناتج فارغ")

            generated_text = clean_generated_text(generated_text)
            title = extract_title(generated_text)

            # الاقتباس التمهيدي للمنشور التالي (باب القصة فقط)
            generated_text = generated_text.replace(
                "[TEASER]",
                NEXT_POST_TEASER,
                1,
            )
            # الخاتمة الثابتة
            final_post = generated_text.replace("[FOOTER]", CHANNEL_FOOTER, 1)
            if "[FOOTER]" in final_post:
                final_post = final_post.replace("[FOOTER]", "").rstrip()
                final_post = f"{final_post}\n\n{CHANNEL_FOOTER}"
            return final_post.strip(), title
        except Exception as error:
            last_error = error
            print(f"تعذر استخدام {model_name}: {str(error)[:200]}")

    raise RuntimeError(f"فشلت جميع نماذج Groq: {last_error}")


def call_telegram(method, payload):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/{method}"
    try:
        response = requests.post(
            url,
            json=payload,
            timeout=30,
        )
        try:
            response_data = response.json()
        except ValueError:
            response_data = {
                "ok": False,
                "description": response.text,
            }
        if response.status_code == 200 and response_data.get("ok") is True:
            return True, response_data
        return False, response_data
    except requests.RequestException as error:
        return False, {
            "ok": False,
            "description": f"خطأ في الاتصال بتيليجرام: {error}",
        }


def send_to_telegram(text):
    return call_telegram(
        "sendMessage",
        {
            "chat_id": CHANNEL_ID,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
    )


def job(post_time):
    section = SECTIONS[post_time]
    print(f"جاري إنشاء منشور جديد لموعد {post_time}")
    try:
        post_content, new_title = generate_unique_post(section)
        success, response_info = send_to_telegram(post_content)
        if success:
            save_to_history(new_title)
            print(f"تم النشر بنجاح: {new_title}")
        else:
            print(f"فشل النشر في تيليجرام: {response_info}")
    except Exception as error:
        print(f"حدث خطأ أثناء تنفيذ المهمة: {error}")


if __name__ == "__main__":
    print("البوت بدأ العمل وينتظر موعد النشر التالي")
    print(f"توقيت الجدولة: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    for post_time in POST_TIMES:
        schedule.every().day.at(post_time).do(
            job, post_time=post_time
        )
        print(f"تمت جدولة منشور الساعة {post_time} بتوقيت اليمن")
    while True:
        schedule.run_pending()
        time.sleep(30)
