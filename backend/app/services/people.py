# app/services/people.py

import os
import re
import requests
from pathlib import Path
from dotenv import load_dotenv

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

from database import SessionLocal
from core.action import trigger_telegram_action
from services.business_tools import save_to_notion


load_dotenv(override=True)


SCOPES = [
    "https://www.googleapis.com/auth/contacts"
]
APP_DIR = Path(__file__).resolve().parent.parent
CONTACTS_WRITE_TOKEN_PATH = APP_DIR / "token.json"
GOOGLE_CREDENTIALS_PATH = APP_DIR / "credentials.json"


def save_to_google_contacts(name, phone):
    """
    Google Contacts içine yeni kişi ekler.
    credentials.json ve token.json backend/app içinde olmalı.
    """
    creds = None

    if CONTACTS_WRITE_TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(
            str(CONTACTS_WRITE_TOKEN_PATH),
            SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            if not GOOGLE_CREDENTIALS_PATH.exists():
                print("❌ credentials.json bulunamadı.")
                return False

            flow = InstalledAppFlow.from_client_secrets_file(
                str(GOOGLE_CREDENTIALS_PATH),
                SCOPES
            )
            creds = flow.run_local_server(port=0)

        with CONTACTS_WRITE_TOKEN_PATH.open("w", encoding="utf-8") as token:
            token.write(creds.to_json())

    try:
        service = build("people", "v1", credentials=creds)

        person = {
            "names": [
                {
                    "givenName": name
                }
            ],
            "phoneNumbers": [
                {
                    "value": phone,
                    "type": "mobile"
                }
            ]
        }

        service.people().createContact(body=person).execute()

        print(f"✅ GOOGLE REHBERE EKLENDİ: {name} - {phone}")

        return True

    except Exception as e:
        print(f"❌ Google Rehber Hatası: {e}")
        return False


def process_telegram_commands():
    """
    Telegram bot mesajlarını kontrol eder.
    Ekle: İsim Telefon       -> Google Contacts'a ekler
    Notion: İsim Telefon     -> Notion'a ekler
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        print("⚠️ TELEGRAM_BOT_TOKEN .env içinde tanımlı değil.")
        return

    url = f"https://api.telegram.org/bot{token}/getUpdates"

    try:
        response = requests.get(url, timeout=10).json()

    except Exception as e:
        print(f"❌ Telegram getUpdates hatası: {e}")
        return

    if not response.get("ok") or not response.get("result"):
        return

    for update in response["result"]:
        msg_data = update.get("message", {})
        text = msg_data.get("text", "")
        update_id = update.get("update_id")

        if not text:
            continue

        # Google Contacts'a ekleme
        if text.startswith("Ekle:"):
            print(f"✅ MESAJ YAKALANDI (GOOGLE): {text}")

            match = re.search(
                r"([A-Za-zÇĞİIÖŞÜçğıöşü\s]+)\s([\d\s\+]+)",
                text.replace("Ekle:", "")
            )

            if match:
                name = match.group(1).strip()
                phone = match.group(2).strip()

                db = SessionLocal()

                try:
                    success = save_to_google_contacts(name, phone)

                    if success:
                        trigger_telegram_action(
                            "telegram",
                            f"✅ {name} rehbere başarıyla eklendi!"
                        )
                    else:
                        trigger_telegram_action(
                            "telegram",
                            f"❌ {name} rehbere eklenemedi."
                        )

                finally:
                    db.close()

        # Notion'a ekleme
        elif text.startswith("Notion:"):
            print(f"✅ MESAJ YAKALANDI (NOTION): {text}")

            match = re.search(
                r"([A-Za-zÇĞİIÖŞÜçğıöşü\s]+)\s([\d\s\+]+)",
                text.replace("Notion:", "")
            )

            if match:
                name = match.group(1).strip()
                phone = match.group(2).strip()

                db = SessionLocal()

                try:
                    success = save_to_notion(name, phone)

                    if success:
                        trigger_telegram_action(
                            "telegram",
                            f"📝 {name} Notion tablosuna başarıyla eklendi!"
                        )
                    else:
                        trigger_telegram_action(
                            "telegram",
                            f"❌ {name} Notion tablosuna eklenemedi."
                        )

                finally:
                    db.close()

        # Offset güncelle
        if update_id is not None:
            try:
                requests.get(
                    f"https://api.telegram.org/bot{token}/getUpdates?offset={update_id + 1}",
                    timeout=10
                )
            except Exception as e:
                print(f"⚠️ Telegram offset güncellenemedi: {e}")


def get_people_services():
    return [
        {
            "id": "google_contacts",
            "name": "Google Contacts",
            "category": "Kişiler",
            "description": "Telegram komutu ile Google rehbere kişi ekler.",
            "triggers": [
                "telegram_command_ekle"
            ],
            "actions": [
                "save_to_google_contacts"
            ]
        },
        {
            "id": "notion_people",
            "name": "Notion Kişi Kaydı",
            "category": "Kişiler",
            "description": "Telegram komutu ile kişi bilgisini Notion'a kaydeder.",
            "triggers": [
                "telegram_command_notion"
            ],
            "actions": [
                "save_to_notion"
            ]
        }
    ]
