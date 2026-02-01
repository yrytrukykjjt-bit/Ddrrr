import telebot
import random
import os
import time
from telebot import types

# ---------------- CONFIG ----------------
BOT_TOKEN = os.environ.get("8269028806:AAHqlP6nDvFAlojq4q66BLrhkSCBo7ni_lE") or "8269028806:AAHqlP6nDvFAlojq4q66BLrhkSCBo7ni_lE"
ADMIN_ID = int(os.environ.get("6582969543") or 6582969543)

bot = telebot.TeleBot(BOT_TOKEN)

# Words for stronger passwords
WORDS = ["Rahul","Aman","Kunal","Ravi","Neha","Priya","Ankit","Sonia","Tanya","Rohan"]

# Store authorized users in memory
authorized_users = set()

# ---------------- UTILITIES ----------------
def generate_number():
    # 9-digit number starting with 6-9
    return random.choice("6789") + ''.join(str(random.randint(0, 9)) for _ in range(8))

def generate_password():
    word = random.choice(WORDS)
    letters = ''.join(random.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(2))
    digits = ''.join(str(random.randint(0,9)) for _ in range(3))
    symbols = random.choice("@#$&*!")  # special character
    # Combine into strong password
    return f"{letters}{word}{digits}{symbols}"

def generate_pairs(count=5):
    # Returns list of tuples: [(num1,pwd1), (num2,pwd2), ...]
    pairs = []
    for _ in range(count):
        pairs.append((generate_number(), generate_password()))
    return pairs

# ---------------- START ----------------
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    markup = types.InlineKeyboardMarkup()
    
    if user_id == ADMIN_ID:
        markup.add(types.InlineKeyboardButton("📱 Generate Numbers 🔢", callback_data="generate"))
        markup.add(types.InlineKeyboardButton("👤 Admin Panel 🔑", callback_data="admin_panel"))
    elif user_id in authorized_users:
        markup.add(types.InlineKeyboardButton("📱 Generate Numbers 🔢", callback_data="generate"))
    else:
        bot.reply_to(message, "❌ You are not authorized yet.\nContact admin 👤 to get access.")
        return
    
    bot.send_message(message.chat.id, "🤖 *Strong Telegram Bot*\nChoose an option below 👇", parse_mode="Markdown", reply_markup=markup)

# ---------------- CALLBACK HANDLER ----------------
@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    user_id = call.from_user.id
    
    # ---------------- USER: GENERATE ----------------
    if call.data == "generate":
        if user_id not in authorized_users and user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ Not authorized!")
            return
        pairs = generate_pairs()
        for num, pwd in pairs:
            markup = types.InlineKeyboardMarkup()
            markup.add(
                types.InlineKeyboardButton(f"📋 Copy Number: {num}", callback_data=f"copy_num_{num}"),
                types.InlineKeyboardButton(f"📋 Copy Password: {pwd}", callback_data=f"copy_pwd_{pwd}")
            )
            bot.send_message(call.message.chat.id, f"Number: {num}\nPassword: {pwd}", reply_markup=markup)
        bot.answer_callback_query(call.id)
    
    # ---------------- COPY HANDLER ----------------
    elif call.data.startswith("copy_num_"):
        num = call.data.replace("copy_num_", "")
        bot.answer_callback_query(call.id, f"✅ Number copied: {num}", show_alert=True)
    elif call.data.startswith("copy_pwd_"):
        pwd = call.data.replace("copy_pwd_", "")
        bot.answer_callback_query(call.id, f"✅ Password copied: {pwd}", show_alert=True)
    
    # ---------------- ADMIN PANEL ----------------
    elif call.data == "admin_panel":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ You are not admin!")
            return
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("Authorize User ✅", callback_data="auth_prompt"))
        markup.add(types.InlineKeyboardButton("List Users 📜", callback_data="list_users"))
        markup.add(types.InlineKeyboardButton("⬅️ Back", callback_data="back"))
        bot.edit_message_text("👤 Admin Panel - choose an option:", call.message.chat.id, call.message.message_id, reply_markup=markup)
        bot.answer_callback_query(call.id)
    
    # ---------------- ADMIN: AUTH PROMPT ----------------
    elif call.data == "auth_prompt":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ Not admin!")
            return
        bot.send_message(call.message.chat.id, "Send user ID to authorize (example: 123456789):")
        bot.register_next_step_handler_by_chat_id(call.message.chat.id, admin_authorize)
        bot.answer_callback_query(call.id)
    
    # ---------------- ADMIN: LIST USERS ----------------
    elif call.data == "list_users":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ Not admin!")
            return
        if not authorized_users:
            text = "No authorized users yet."
        else:
            text = "📜 Authorized Users:\n" + "\n".join(str(uid) for uid in authorized_users)
        bot.send_message(call.message.chat.id, text)
        bot.answer_callback_query(call.id)
    
    # ---------------- BACK ----------------
    elif call.data == "back":
        start(call.message)
        bot.answer_callback_query(call.id)

# ---------------- ADMIN AUTHORIZE FUNCTION ----------------
def admin_authorize(message):
    try:
        user_id = int(message.text)
        authorized_users.add(user_id)
        bot.reply_to(message, f"✅ User {user_id} authorized successfully 👌")
    except ValueError:
        bot.reply_to(message, "❌ Invalid user ID. Please send numbers only.")

# ---------------- RUN BOT WITH AUTO-RESTART ----------------
while True:
    try:
        print("🤖 Strong inline-button bot running...")
        bot.infinity_polling(timeout=120, long_polling_timeout=120)
    except Exception as e:
        print(f"⚠️ Bot crashed with error: {e}\nRestarting in 5 seconds...")
        time.sleep(5)