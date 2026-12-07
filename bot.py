import os
from threading import Thread
from flask import Flask, send_from_directory
import telebot
from telebot import types

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)


@app.route("/")
def home():
    index_path = os.path.join(BASE_DIR, "index.html")
    if os.path.exists(index_path):
        return send_from_directory(BASE_DIR, "index.html")
    return "BabyGram server is running!"


@app.route("/tonconnect-manifest.json")
def tonconnect_manifest():
    manifest_path = os.path.join(BASE_DIR, "tonconnect-manifest.json")
    if os.path.exists(manifest_path):
        return send_from_directory(
            BASE_DIR,
            "tonconnect-manifest.json",
            mimetype="application/json",
        )
    return ("Manifest not found", 404)


@app.route("/<path:filename>")
def static_files(filename):
    file_path = os.path.join(BASE_DIR, filename)
    if os.path.isfile(file_path):
        return send_from_directory(BASE_DIR, filename)
    return ("Not found", 404)


def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)


TOKEN = os.environ.get("TOKEN", "").strip()
bot = telebot.TeleBot(TOKEN) if TOKEN else None


if bot is not None:
    @bot.message_handler(commands=["start", "help"])
    def send_welcome(message):
        markup = types.InlineKeyboardMarkup(row_width=1)
        mini_app_url = "https://babygramcoin.github.io/babygram-game/"
        btn_app = types.InlineKeyboardButton(
            text="Open BabyGram",
            web_app=types.WebAppInfo(url=mini_app_url),
        )
        markup.add(btn_app)

        bot.send_message(
            message.chat.id,
            "Welcome to BabyGram! Tap the button below to launch the mini app.",
            reply_to_message_id=message.message_id,
            reply_markup=markup,
        )

    @bot.message_handler(func=lambda message: True)
    def handle_messages(message):
        bot.reply_to(
            message,
            "Message received. Use /start to open BabyGram.",
        )


def start_bot():
    if bot is None:
        print("TOKEN environment variable is not set. Running web server only.")
        return
    print("Bot is running with Telegram messages and web server...")
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    web_thread = Thread(target=run_web, daemon=True)
    web_thread.start()
    start_bot()
