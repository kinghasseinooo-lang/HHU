import telebot
from telebot import types
import subprocess
import os

# ضع توكن بوت المصنع الخاص بك هنا
API_TOKEN = '8523010431:AAGmfBuU0zgRv9fQdQ8tlN8zqsWRABnpcds'
ADMIN_ID = 7481039233  # ضع معرفك (ID) هنا لتتمكن من التحكم

bot = telebot.TeleBot(API_TOKEN)

# قاعدة بيانات وهمية لتخزين البوتات (يفضل استخدام SQL في المشاريع الكبيرة)
user_bots = {}

# --- لوحة التحكم الخاصة بالمطور ---
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("صنع بوت جديد ➕", callback_data="create_bot")
    btn2 = types.InlineKeyboardButton("بوتاتي المصنوعة 🤖", callback_data="my_bots")
    btn3 = types.InlineKeyboardButton("الدعم الفني 🛠", url="https://t.me/YourUsername")
    markup.add(btn1, btn2, btn3)
    
    welcome_text = (
        f"مرحباً بك {message.from_user.first_name} في مصنع البوتات المتطور.\n\n"
        "يمكنك إنشاء بوتك الخاص وإدارته بالكامل من هنا."
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)

# --- معالجة الضغط على الأزرار ---
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    if call.data == "create_bot":
        msg = bot.send_message(call.message.chat.id, "أرسل الآن توكن البوت (من @BotFather):")
        bot.register_next_step_handler(msg, save_token)
    
    elif call.data == "my_bots":
        if call.from_user.id in user_bots:
            bot.answer_callback_query(call.id, "جارٍ جلب قائمة بوتاتك...")
            # عرض قائمة البوتات هنا
        else:
            bot.answer_callback_query(call.id, "لم تقم بصنع أي بوت بعد!", show_alert=True)

# --- وظيفة حفظ التوكن وتشغيل البوت الفرعي ---
def save_token(message):
    token = message.text
    user_id = message.from_user.id
    
    # التحقق من صحة التوكن (بسيط)
    if ":" not in token:
        bot.send_message(message.chat.id, "⚠️ التوكن غير صحيح، يرجى المحاولة مرة أخرى.")
        return

    bot.send_message(message.chat.id, "⏳ جارٍ إنشاء ملفات البوت وتشغيل النظام...")

    # إنشاء ملف مستقل للبوت الجديد
    file_name = f"bot_{user_id}.py"
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(f"""
import telebot
bot = telebot.TeleBot('{token}')

@bot.message_handler(commands=['start'])
def sub_start(message):
    bot.send_message(message.chat.id, "أهلاً بك! أنا بوت مصنوع من خلال المصنع الرئيسي.")

bot.polling()
        """)

    # تشغيل البot كعملية مستقلة في السيرفر
    subprocess.Popen(["python", file_name])
    
    user_bots[user_id] = token
    bot.send_message(message.chat.id, "✅ تم تشغيل بوتك بنجاح! اذهب وجربه الآن.")

# --- لوحة تحكم الإدارة (للمطور فقط) ---
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id == ADMIN_ID:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add("عدد المستخدمين", "إرسال إذاعة")
        bot.send_message(message.chat.id, "أهلاً بك في لوحة الإدارة:", reply_markup=markup)

bot.polling()
