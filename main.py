import telebot
from telebot import types
import json, os

BOT_TOKEN = os.getenv("BOT_TOKEN") or "8585096387:AAHNrx3_2Lb8hz-gTjjKcfrcUvWq41OFD_Y"
ADMIN_ID = int(os.getenv("ADMIN_ID") or 8100614908)
bot = telebot.TeleBot(BOT_TOKEN)

DATA_FILE = "data.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"subjects": {}, "admins": [ADMIN_ID]}, f, ensure_ascii=False, indent=2)
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

data = load_data()

# ===== رسالة الترحيب =====
def welcome_message(name):
    return f"👋 مرحباً {name}!\n📚 هذا هو بوت قسم الأمن السيبراني – جامعة ذمار.\nاختر المادة لعرض الكتب والملخصات:"

# ===== /start =====
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    for subject in data["subjects"]:
        markup.add(types.InlineKeyboardButton(f"📘 {subject}", callback_data=f"subject_{subject}"))
    bot.send_message(message.chat.id, welcome_message(message.from_user.first_name), reply_markup=markup)

# ===== عرض الكتب والملخصات =====
@bot.callback_query_handler(func=lambda call: call.data.startswith("subject_"))
def show_subject(call):
    subject = call.data.split("_", 1)[1]
    items = data["subjects"].get(subject, [])
    if not items:
        bot.send_message(call.message.chat.id, "📭 لا توجد ملفات حالياً لهذه المادة.")
        return
    markup = types.InlineKeyboardMarkup()
    for item in items:
        markup.add(types.InlineKeyboardButton(f"📄 {item['title']}", url=item["link"]))
    bot.send_message(call.message.chat.id, f"📚 ملفات {subject}:", reply_markup=markup)

# ===== أوامر المشرف =====
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id not in data["admins"]:
        return bot.send_message(message.chat.id, "❌ ليس لديك صلاحية الوصول.")
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("➕ إضافة مادة", "📕 إضافة ملف", "👤 إضافة مشرف", "📋 عرض المواد")
    bot.send_message(message.chat.id, "⚙️ لوحة التحكم الإدارية", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "➕ إضافة مادة")
def add_subject(message):
    if message.from_user.id not in data["admins"]: return
    msg = bot.send_message(message.chat.id, "📘 أرسل اسم المادة:")
    bot.register_next_step_handler(msg, process_subject)

def process_subject(message):
    subject = message.text.strip()
    data["subjects"][subject] = []
    save_data(data)
    bot.send_message(message.chat.id, f"✅ تمت إضافة المادة: {subject}")

@bot.message_handler(func=lambda m: m.text == "📕 إضافة ملف")
def add_file(message):
    if message.from_user.id not in data["admins"]: return
    msg = bot.send_message(message.chat.id, "📘 أرسل اسم المادة:")
    bot.register_next_step_handler(msg, process_file_subject)

def process_file_subject(message):
    subject = message.text.strip()
    if subject not in data["subjects"]:
        bot.send_message(message.chat.id, "❌ المادة غير موجودة.")
        return
    msg = bot.send_message(message.chat.id, "📄 أرسل اسم الملف (كتاب أو ملخص):")
    bot.register_next_step_handler(msg, lambda m: process_file_title(m, subject))

def process_file_title(message, subject):
    title = message.text.strip()
    msg = bot.send_message(message.chat.id, "🔗 أرسل رابط الملف:")
    bot.register_next_step_handler(msg, lambda m: save_file_link(m, subject, title))

def save_file_link(message, subject, title):
    link = message.text.strip()
    data["subjects"][subject].append({"title": title, "link": link})
    save_data(data)
    bot.send_message(message.chat.id, f"✅ تمت إضافة {title} إلى {subject}")

@bot.message_handler(func=lambda m: m.text == "👤 إضافة مشرف")
def add_admin(message):
    if message.from_user.id != ADMIN_ID:
        return bot.send_message(message.chat.id, "❌ فقط المشرف الأعلى يمكنه إضافة مشرفين.")
    msg = bot.send_message(message.chat.id, "👤 أرسل معرف المستخدم (ID):")
    bot.register_next_step_handler(msg, process_admin)

def process_admin(message):
    new_admin = int(message.text.strip())
    if new_admin not in data["admins"]:
        data["admins"].append(new_admin)
        save_data(data)
    bot.send_message(message.chat.id, f"✅ تمت إضافة المشرف {new_admin}")

@bot.message_handler(func=lambda m: m.text == "📋 عرض المواد")
def list_subjects(message):
    if not data["subjects"]:
        bot.send_message(message.chat.id, "📭 لا توجد مواد بعد.")
        return
    msg = "\n".join([f"📘 {s}" for s in data["subjects"]])
    bot.send_message(message.chat.id, f"🧾 المواد الحالية:\n{msg}")

# ===== تشغيل =====
def start_bot():
    bot.infinity_polling()