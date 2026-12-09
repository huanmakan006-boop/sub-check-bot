import os
import telebot
from telebot import types

BOT_TOKEN = os.environ['BOT_TOKEN']
CHANNEL_USERNAME = "@Tether_Hash"

bot = telebot.TeleBot(BOT_TOKEN)

def is_subscribed(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False

def send_subscribe_prompt(chat_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME.strip('@')}"))
    markup.add(types.InlineKeyboardButton("✅ Я подписался", callback_data="check_sub"))
    bot.send_message(chat_id, f"Чтобы получить доступ к боту, подпишитесь на канал {CHANNEL_USERNAME}, затем нажмите кнопку ниже.", reply_markup=markup)

@bot.message_handler(commands=['start'])
def start(message):
    if is_subscribed(message.from_user.id):
        bot.send_message(message.chat.id, "Добро пожаловать! Доступ открыт ✅")
    else:
        send_subscribe_prompt(message.chat.id)

@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_sub(call):
    if is_subscribed(call.from_user.id):
        bot.answer_callback_query(call.id, "Подписка подтверждена!")
        bot.send_message(call.message.chat.id, "Отлично, доступ открыт ✅")
    else:
        bot.answer_callback_query(call.id, "Вы ещё не подписаны ❌", show_alert=True)

bot.infinity_polling()
