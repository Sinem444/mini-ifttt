# app/services/notifications.py

def get_notifications_services():
    return [
        {
            "id": "telegram",
            "name": "Telegram",
            "category": "Bildirimler",
            "description": "Telegram botu üzerinden bildirim gönderir.",
            "triggers": [
                "notification_requested"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        },
        {
            "id": "email",
            "name": "E-posta",
            "category": "Bildirimler",
            "description": "SMTP üzerinden e-posta bildirimi gönderebilir.",
            "triggers": [
                "email_notification_requested"
            ],
            "actions": [
                "send_email_notification"
            ]
        }
    ]

    import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

token = os.getenv("NOTION_API_TOKEN")
database_id = os.getenv("NOTION_DATABASE_ID")

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

url = f"https://api.notion.com/v1/databases/{database_id}/query"

payload = {
    "page_size": 10
}

response = requests.post(url, headers=headers, json=payload)

print("STATUS:", response.status_code)

data = response.json()

for item in data.get("results", []):
    props = item.get("properties", {})
    title_text = "Başlık yok"

    for prop_name, prop_value in props.items():
        if prop_value.get("type") == "title":
            title_parts = prop_value.get("title", [])
            if title_parts:
                title_text = "".join([p.get("plain_text", "") for p in title_parts])

    print("-----")
    print("Başlık:", title_text)
    print("URL:", item.get("url"))