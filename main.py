from telethon import TelegramClient, events
import requests
import os
from dotenv import load_dotenv
import json
import asyncio
import time

load_dotenv()

api_id = int(os.getenv("TELEGRAM_API_ID"))
api_hash = os.getenv("TELEGRAM_API_HASH")

DIFY_API_URL = os.getenv("DIFY_API_URL")
DIFY_KEY = os.getenv("DIFY_API_KEY")

client = TelegramClient("session_name", api_id, api_hash)

@client.on(events.NewMessage(incoming=True))
async def handler(event):

    if event.out or not event.is_private:
        return

    text = event.message.message
    if not text:
        return

    try:
        resp = requests.post(
            DIFY_API_URL,
            json={
                "inputs": {"input": text},
                "response_mode": "blocking",
                "user": str(event.sender_id)
            },
            headers={
                "Authorization": f"Bearer {DIFY_KEY}",
                "Content-Type": "application/json"
            },
            timeout=60
        )

        data = resp.json()

        if data.get("data", {}).get("status") == "succeeded":
            outputs = data["data"]["outputs"]
            answer = outputs.get("text") or outputs.get("output") or str(next(iter(outputs.values())))
        elif "429" in str(data.get("data", {}).get("error", "")):
            answer = "Превышен лимит. Подожди немного."
        else:
            answer = "Ошибка обработки ответа."

    except Exception as e:
        print(f"Ошибка: {e}")
        answer = "Ошибка соединения с Dify."

    await event.reply(answer)


print("Бот запущен...")
client.start()
client.run_until_disconnected()
