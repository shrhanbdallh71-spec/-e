from flask import Flask, request
import telebot
from main import bot, start_bot

app = Flask(__name__)

@app.route('/')
def home():
    return "CyberSec Dhamar Bot Active ✅"

@app.route('/' + bot.token, methods=['POST'])
def getMessage():
    json_str = request.get_data().decode('UTF-8')
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return "OK", 200

if __name__ == "__main__":
    import os
    from main import bot
    import requests

    URL = os.getenv("RENDER_EXTERNAL_URL") or "https://your-app-url.onrender.com"
    webhook_url = f"{URL}/{bot.token}"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))