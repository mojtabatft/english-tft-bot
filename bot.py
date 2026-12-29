# English TFT Unlock Bot - نسخه نهایی کامل
# مطابق دقیق دستور کاربر و ساختار چنل

import logging
import asyncio
from datetime import timedelta
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ConversationHandler,
    filters, ContextTypes
)

TOKEN = "9251970924:AAH27rIMlFzVnW122nmV2exvf8Uh06TflUk"
ADMIN_ID = 123456789  # آیدی عددی خودتان را جایگزین کنید
CHANNEL = "@unlocktftbottt"

(PHONE, INTRO, PLACEMENT_START, PLACEMENT, LEVEL, DAY1, QUIZ1, DAY2, QUIZ2, DAY3, FINAL) = range(11)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

WELCOME = """سلام! به آکادمی English TFT خوش اومدی 🌟
ما قراره تو ۳ روز، مسیر یادگیری تو رو متحول کنیم. برای اینکه بتونیم بورسیه ویژه، جوایز و محتوای اختصاصی رو بر اساس سطح خودت برات بفرستیم، اول باید یک “شناسه کاربری” داشته باشی."""

INTRO = """در این مینی‌دوره ۳ روزه، ما در کنار تو هستیم تا زبان انگلیسی رو به شکل اصولی و کاربردی یاد بگیری:
✅ روند کار:
۱. تعیین سطح هوشمند توسط ربات برای تعیین مسیر اختصاصی.
۲. دریافت آموزش‌های اختصاصی متناسب با سطح شما.
۳. انجام کوییزهای روزانه برای تثبیت مطالب.
🎁 بورسیه و فرصت‌های ویژه:
شانس دریافت بورسیه آموزشی TFT.
فرصت استخدام در مجموعه با درآمد ۵۰ میلیون تومان.
هدایا: آیفون ۱۷، ۵ جایزه ۱۰۰ میلیونی، ۱۰ جایزه ۵ میلیونی و دوره‌های جامع آموزشی.
⚠️ نکته طلایی برای جوایز:
حتماً کلیدواژه‌های (Keywords) هر جلسه رو یادداشت کن؛ چون برای دریافت دوره رایگان ۵/۲۰۰ میلیونی، باید اون‌ها رو در پایان دوره برامون ارسال کنی.
آماده‌ای؟ بزن بریم برای شروع! 🚀"""

QUESTIONS = [
    {"text": "Choose the correct answer:\nI ___ a student.", "opts": ["am", "is", "are"], "correct": "am"},
    {"text": "She ___ coffee every morning.", "opts": ["drink", "drinks", "drinking"], "correct": "drinks"},
    {"text": "If I have time tomorrow, I ___ you.", "opts": ["call", "will call", "called"], "correct": "will call"},
    {"text": "By the time we arrived, the meeting ___.", "opts": ["started", "had started", "has started"], "correct": "had started"},
    {"text": "Not only ___ late, but he also forgot the documents.", "opts": ["he was", "was he", "he is"], "correct": "was he"},
]

LEVEL_MSG = {
    "elementary": """🎯 نتیجه تعیین سطح شما آماده شد!

تبریک می‌گیم دوست من! 🌟

بر اساس پاسخ‌هات، سطح فعلی زبان انگلیسی تو: **مبتدی (Elementary)**

این یعنی تو دقیقاً تو نقطه‌ای هستی که با یک برنامه درست، می‌تونی سریع‌ترین رشد رو تجربه کنی. ما مسیر ۳ روزه‌ی اختصاصی‌ت رو طوری چیدیم که بدون ترس و با جملات کاربردی، استارت مکالمه‌ت رو بزنی.

یادت باشه: برای ورود به لیست بررسی بورسیه و برنده شدن جوایز، باید این ۳ روز رو با ما همراه باشی و کوییزها رو انجام بدی.

آماده‌ای؟ 🚀""",
    "intermediate": """🎯 نتیجه تعیین سطح شما آماده شد!

تبریک می‌گیم! 🌟
سطح فعلی زبان انگلیسی تو: **Intermediate (متوسط)**

مسیر ۳ روزه اختصاصی برات آماده شده. همراهی‌ات شانس بورسیه و جوایز را بیشتر می‌کند.

آماده‌ای؟ 🚀""",
    "advanced": """🎯 نتیجه تعیین سطح شما آماده شد!

تبریک می‌گیم! 🌟

بر اساس پاسخ‌هات، سطح فعلی زبان انگلیسی تو: **پیشرفته (Advanced)**

تبریک! تو از سدهای اولیه عبور کردی. حالا وقتشه روی ظرافت‌های نیتیو تمرکز کنی. مسیر ۳ روزه‌ی اختصاصی‌ت آماده است.

آماده‌ای تا انگلیسی‌ت رو به سطح بالاتری برسونی؟ 🚀"""
}

MEDIA = {
    "elementary": {"day1": [15,16,17,18], "day2": [22,23,24,25,26], "day3": [29,30,31,32,33], "quiz1": [20], "quiz2": [27], "reminders": [22,23]},
    "intermediate": {"day1": [40,41,42,43], "day2": [46,47,48,49,50], "day3": [53,54,55,56], "quiz1": [44], "quiz2": [51], "reminders": [46,47]},
    "advanced": {"day1": [66,67,72], "day2": [70,71,73,74,79], "day3": [77,78,80,81], "quiz1": [68], "quiz2": [75], "reminders": [70,71]},
}

CONGRATS = """🎉 تبریک! کوییز رو با موفقیت انجام دادی ✅
تو قدم بعدی مسیر ۳ روزه رو برداشتی و این یعنی برای یادگیری جدی هستی.
📚 جلسه بعدی تا کمتر از ۲۴ ساعت دیگه برات ارسال می‌شه.
تا شب هم ویس‌های یادآوری برات می‌فرستیم 🎧"""

FINAL_MSG = """🎉 تبریک!
تو هر ۳ جلسه English Unlock رو با موفقیت تموم کردی 👏
حالا وقتشه هدیه‌های ویژه‌ت رو دریافت کنی 🚀
فقط کافیه نام و نام خانوادگی‌ت رو بنویسی تا:
تو قرعه‌کشی آیفون ۱۷ شرکت داده بشی
و از بورسیه ۷۵٪ دوره‌های آموزشی استفاده کنی."""

SUCCESS = """✅ تبریک😍اطلاعاتت با موفقیت ثبت شد.
تو وارد لیست بررسی بورسیه ۷۵٪ English TFT و قرعه‌کشی آیفون ۱۷ شدی 🎁
تا کمتر از ۲۴ ساعت آینده سوپرکوچ‌های آکادمی باهات تماس می‌گیرن.
لطفاً در دسترس باش 📞"""

async def copy_msgs(context, chat_id, msg_ids):
    tasks = [context.bot.copy_message(chat_id=chat_id, from_chat_id=CHANNEL, message_id=mid) for mid in msg_ids]
    try:
        await asyncio.gather(*tasks, return_exceptions=True)
    except Exception as e:
        logger.error(e)

async def send_reminders(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    await context.bot.send_message(job.chat_id, "🎧 ویس‌های یادآوری ویژه:")
    await copy_msgs(context, job.chat_id, MEDIA[job.data]["reminders"])

async def auto_day2(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    level = job.data
    await context.bot.send_message(job.chat_id, "📚 آموزش روز دوم به صورت خودکار ارسال شد:")
    await copy_msgs(context, job.chat_id, MEDIA[level]["day2"])
    await context.bot.send_message(job.chat_id, "بعد از اتمام کوییز دکمه را بزنید:", 
        reply_markup=ReplyKeyboardMarkup([["✅ کوییز روز دوم انجام شد"]], resize_keyboard=True))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[KeyboardButton("📱 ارسال شماره تماس", request_contact=True)]]
    await update.message.reply_text(WELCOME, reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True))
    return PHONE

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.contact:
        await update.message.reply_text("لطفاً از دکمه ارسال شماره استفاده کنید.")
        return PHONE
    context.user_data["phone"] = update.message.contact.phone_number
    await update.message.reply_text("شماره ثبت شد ✅", reply_markup=ReplyKeyboardRemove())
    await copy_msgs(context, update.effective_chat.id, [4])
    await update.message.reply_text(INTRO)
    await update.message.reply_text("برای ادامه:", reply_markup=ReplyKeyboardMarkup([["🔘 شخصی‌سازی مسیر آموزش"]], resize_keyboard=True))
    return INTRO

async def to_placement(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("بسیار عالی! برای اینکه بتونیم بهترین آموزش‌ها رو بر اساس نیاز شما واستون در نظر بگیریم لازمه بدونیم هدفتون از یادگیری انگلیسی چیه و چه سطحی دارید؟")
    await update.message.reply_text("برای شروع تست تعیین سطح:", reply_markup=ReplyKeyboardMarkup([["🚀 شروع تعیین سطح"]], resize_keyboard=True))
    return PLACEMENT_START

async def start_placement(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.update({"score": 0, "qi": 0})
    await ask_q(update, context)
    return PLACEMENT

async def ask_q(update, context):
    q = QUESTIONS[context.user_data["qi"]]
    kb = [[o] for o in q["opts"]]
    await update.message.reply_text(q["text"], reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True))

async def answer_q(update: Update, context: ContextTypes.DEFAULT_TYPE):
    qi = context.user_data.get("qi", 0)
    if qi < len(QUESTIONS) and update.message.text == QUESTIONS[qi].get("correct"):
        context.user_data["score"] = context.user_data.get("score", 0) + 1
    context.user_data["qi"] = qi + 1
    if context.user_data["qi"] < len(QUESTIONS):
        await ask_q(update, context)
        return PLACEMENT
    s = context.user_data.get("score", 0)
    level = "elementary" if s <= 2 else "intermediate" if s <= 4 else "advanced"
    context.user_data["level"] = level
    await update.message.reply_text(LEVEL_MSG[level], reply_markup=ReplyKeyboardRemove())
    await update.message.reply_text("برای شروع آموزش روز اول:", reply_markup=ReplyKeyboardMarkup([["📚 دریافت آموزش روز اول"]], resize_keyboard=True))
    return LEVEL

async def day1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    level = context.user_data.get("level", "elementary")
    chat_id = update.effective_chat.id
    await update.message.reply_text(f"🚀 آموزش روز اول سطح {level.capitalize()}")
    await copy_msgs(context, chat_id, MEDIA[level]["day1"])
    await update.message.reply_text("حالا در کوییز جلسه اول شرکت کنید:", reply_markup=ReplyKeyboardMarkup([["🔘 شرکت در کوییز جلسه اول"]], resize_keyboard=True))
    if context.job_queue:
        context.job_queue.run_once(send_reminders, timedelta(hours=2), chat_id=chat_id, data=level)
        context.job_queue.run_once(auto_day2, timedelta(hours=24), chat_id=chat_id, data=level)
    return DAY1

async def send_quiz1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    level = context.user_data.get("level", "elementary")
    await update.message.reply_text("📝 کوییز جلسه اول:")
    await copy_msgs(context, update.effective_chat.id, MEDIA[level]["quiz1"])
    await update.message.reply_text("بعد از انجام کوییز دکمه را بزنید:", reply_markup=ReplyKeyboardMarkup([["✅ کوییز روز اول انجام شد"]], resize_keyboard=True))
    return QUIZ1

async def after_quiz1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(CONGRATS)
    await update.message.reply_text("برای ادامه به روز دوم:", reply_markup=ReplyKeyboardMarkup([["📚 دریافت آموزش روز دوم"]], resize_keyboard=True))
    return DAY2

async def day2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    level = context.user_data.get("level", "elementary")
    await update.message.reply_text("📚 آموزش روز دوم")
    await copy_msgs(context, update.effective_chat.id, MEDIA[level]["day2"])
    await update.message.reply_text("حالا در کوییز جلسه دوم شرکت کنید:", reply_markup=ReplyKeyboardMarkup([["🔘 شرکت در کوییز جلسه دوم"]], resize_keyboard=True))
    return DAY2

async def send_quiz2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    level = context.user_data.get("level", "elementary")
    await update.message.reply_text("📝 کوییز جلسه دوم:")
    await copy_msgs(context, update.effective_chat.id, MEDIA[level]["quiz2"])
    await update.message.reply_text("بعد از انجام کوییز دکمه را بزنید:", reply_markup=ReplyKeyboardMarkup([["✅ کوییز روز دوم انجام شد"]], resize_keyboard=True))
    return QUIZ2

async def after_quiz2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(CONGRATS)
    await update.message.reply_text("برای ادامه به روز سوم:", reply_markup=ReplyKeyboardMarkup([["📚 دریافت آموزش روز سوم"]], resize_keyboard=True))
    return DAY3

async def day3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    level = context.user_data.get("level", "elementary")
    await update.message.reply_text("🚀 آموزش روز سوم (آخرین جلسه)")
    await copy_msgs(context, update.effective_chat.id, MEDIA[level]["day3"])
    await update.message.reply_text("برای دریافت هدیه و بورسیه VIP:", reply_markup=ReplyKeyboardMarkup([["🎁 دریافت هدایا و بورسیه VIP"]], resize_keyboard=True))
    return DAY3

async def final(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(FINAL_MSG, reply_markup=ReplyKeyboardRemove())
    await update.message.reply_text("لطفاً نام و نام خانوادگی خود را بنویسید:")
    return FINAL

async def save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text
    phone = context.user_data.get("phone", "-")
    level = context.user_data.get("level", "-")
    uid = update.effective_user.id
    uname = update.effective_user.username or "-"
    try:
        await context.bot.send_message(ADMIN_ID, f"🎯 لید جدید\nنام: {name}\nشماره: {phone}\nسطح: {level}\n@{uname}\nID: {uid}")
    except:
        pass
    await update.message.reply_text(SUCCESS)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("لغو شد.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def main():
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            PHONE: [MessageHandler(filters.CONTACT | filters.TEXT & ~filters.COMMAND, get_phone)],
            INTRO: [MessageHandler(filters.TEXT & ~filters.COMMAND, to_placement)],
            PLACEMENT_START: [MessageHandler(filters.TEXT & ~filters.COMMAND, start_placement)],
            PLACEMENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, answer_q)],
            LEVEL: [MessageHandler(filters.TEXT & ~filters.COMMAND, day1)],
            DAY1: [MessageHandler(filters.Regex("کوییز جلسه اول") & ~filters.COMMAND, send_quiz1),
                   MessageHandler(filters.TEXT & ~filters.COMMAND, day1)],
            QUIZ1: [MessageHandler(filters.TEXT & ~filters.COMMAND, after_quiz1)],
            DAY2: [MessageHandler(filters.Regex("کوییز جلسه دوم") & ~filters.COMMAND, send_quiz2),
                   MessageHandler(filters.TEXT & ~filters.COMMAND, day2)],
            QUIZ2: [MessageHandler(filters.TEXT & ~filters.COMMAND, after_quiz2)],
            DAY3: [MessageHandler(filters.TEXT & ~filters.COMMAND, day3)],
            FINAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, save)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    print("Bot final version running...")
    app.run_polling()

if __name__ == "__main__":
    main()
