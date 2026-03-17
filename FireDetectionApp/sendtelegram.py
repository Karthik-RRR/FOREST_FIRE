import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Retrieve credentials
BOT_TOKEN = "AAHvNF0NozFzEQQheVtAnnVatwpKn7ObnwY"
CHAT_ID = "5937806674"

def send_telegram_alert(message):
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
    payload = {
        'chat_id': CHAT_ID,
        'text': message
    }

    try:
        response = requests.post(url, data=payload)
        print("Status:", response.status_code)
        print("Response:", response.text)

        if response.status_code != 200:
            print("❌ Telegram API Error:", response.text)

    except Exception as e:
        print("❌ Telegram Request Failed:", e)

# Example call
send_telegram_alert("🔥 Test fire alert from function")
