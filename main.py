import os
import telebot
from telebot import types

BOT_TOKEN = os.environ['BOT_TOKEN']
CHANNEL_USERNAME = "@TetherHashTGK"

bot = telebot.TeleBot(BOT_TOKEN)

def is_subscribed(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception as e:
    print(f"Subscription error: {e}", flush=True)
    return False

def send_subscribe_prompt(chat_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME.strip('@')}"))
    markup.add(types.InlineKeyboardButton("✅ Я подписался", callback_data="check_sub"))
    bot.send_message(chat_id, f"Чтобы получить доступ к боту, подпишитесь на канал {CHANNEL_USERNAME}, затем нажмите кнопку ниже.", reply_markup=markup)

@bot.message_handler(commands=['start'])
def start(message):
    if is_subscribed(message.from_user.id):
        bot.send_message(message.chat.id, "Добро пожаловать! Доступ открыт ✅\n\nОткрыть майнер 👉 https://t.me/TetherMiner_bot ✅")
    else:
        send_subscribe_prompt(message.chat.id)

@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_sub(call):
    if is_subscribed(call.from_user.id):
        bot.answer_callback_query(call.id, "Подписка подтверждена!")
        bot.send_message(call.message.chat.id, "Отлично, доступ открыт ✅\n\nОткрыть майнер 👉 https://t.me/TetherMiner_bot")
    else:
        bot.answer_callback_query(call.id, "Вы ещё не подписаны ❌", show_alert=True)

from flask import Flask, abort, request
from waitress import serve
import hmac

app = Flask(__name__)
secret = os.environ["WEBHOOK_SECRET"]

@app.get("/")
def health():
    return "OK"

@app.post("/telegram")
def telegram():
    received = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not hmac.compare_digest(received, secret):
        abort(403)
    update = types.Update.de_json(request.get_json())
    bot.process_new_updates([update])
    return "OK"

if __name__ == "__main__":
    bot.set_webhook(
        url=os.environ["RENDER_EXTERNAL_URL"] + "/telegram",
        secret_token=secret,
    )
    serve(app, host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))

