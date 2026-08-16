import sqlite3
import random
import string
import requests
import time
from datetime import datetime
import os

TOKEN = "8914605692:AAGaR94xbsWV02_R00T2rDSmOgGHS9qTX14"  # Твой токен

def get_db():
    # Render даёт временную файловую БД
    return sqlite3.connect("black.db")

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS pending_links (
        code TEXT PRIMARY KEY,
        player_id TEXT,
        telegram_id INTEGER DEFAULT NULL,
        expires_at DATETIME DEFAULT (datetime('now', '+5 minutes'))
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS players (
        player_id TEXT PRIMARY KEY,
        nickname TEXT,
        telegram_id INTEGER DEFAULT NULL
    )''')
    conn.commit()
    conn.close()

def generate_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    try:
        requests.post(url, data=data)
    except:
        pass

def handle_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()
    user_id = message["from"]["id"]
    
    if text == "/start":
        send_message(chat_id, 
            "👋 Привет! Я бот для привязки аккаунта.\n"
            "Нажми /link, чтобы получить код для игры."
        )
    elif text == "/link":
        code = generate_code()
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM pending_links WHERE telegram_id=?", (user_id,))
        cur.execute(
            "INSERT INTO pending_links (code, telegram_id, expires_at) VALUES (?, ?, datetime('now', '+5 minutes'))",
            (code, user_id)
        )
        conn.commit()
        conn.close()
        
        send_message(chat_id,
            f"🔑 Ваш код для привязки: <b>{code}</b>\n\n"
            "Введите этот код в игре командой:\n"
            f"<code>/link {code}</code>\n\n"
            "⏳ Код действует 5 минут."
        )
    else:
        send_message(chat_id, "❌ Неизвестная команда. Используйте /start или /link")

def main():
    init_db()
    print("🤖 Бот запущен!")
    offset = None
    
    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
            params = {"timeout": 60, "offset": offset}
            response = requests.get(url, params=params, timeout=60)
            updates = response.json()
            
            if updates.get("ok"):
                for update in updates.get("result", []):
                    offset = update["update_id"] + 1
                    if "message" in update:
                        handle_message(update["message"])
        except Exception as e:
            print(f"Ошибка: {e}")
        time.sleep(1)

if __name__ == "__main__":
    main()
