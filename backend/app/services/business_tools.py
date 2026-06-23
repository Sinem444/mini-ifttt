# app/services/business_tools.py

import os
import urllib.parse
import datetime
import requests
import imaplib
import email
import smtplib
import html
import re
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from email.header import decode_header, make_header
from email.utils import parseaddr
from email.message import EmailMessage
from email.utils import parseaddr

from sqlalchemy.orm import Session

from models import Rule
from core.action import trigger_telegram_action
from services.ai import ask_gemini, ask_chatgpt


load_dotenv(override=True)


def get_env_value(key):
    return os.getenv(key)

def decode_mime_text(value):
    if not value:
        return ""

    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return str(value)

def send_email_notification(to_email, subject, body):
    """
    SMTP üzerinden e-posta bildirimi gönderir.
    .env:
    SMTP_EMAIL
    SMTP_APP_PASSWORD
    """
    smtp_email = get_env_value("SMTP_EMAIL")
    smtp_app_password = get_env_value("SMTP_APP_PASSWORD")

    msg = EmailMessage()
    msg.set_content(body)

    msg["Subject"] = subject
    msg["From"] = smtp_email or "otomasyon.botu@gmail.com"
    msg["To"] = to_email

    try:
        if not smtp_email or not smtp_app_password:
            raise RuntimeError("SMTP_EMAIL veya SMTP_APP_PASSWORD .env içinde tanımlı değil.")

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(smtp_email, smtp_app_password)
            smtp.send_message(msg)

        print("✅ E-posta başarıyla iletildi.")
        return True

    except Exception as e:
        print(f"❌ Mail gönderilemedi: {e}")
        return False


def send_business_notification(channel, notify_email, subject, body):
    """
    İş araçları çıktısını Telegram veya e-posta ile gönderir.
    """
    if channel == "email" and notify_email:
        return send_email_notification(notify_email, subject, body)

    trigger_telegram_action("telegram", body)
    return True


def create_notion_page(title, content):
    """
    Notion database içine yeni sayfa oluşturur.
    .env:
    NOTION_API_TOKEN
    NOTION_DATABASE_ID
    """
    notion_api_token = get_env_value("NOTION_API_TOKEN")
    notion_database_id = get_env_value("NOTION_DATABASE_ID")

    if not notion_api_token or not notion_database_id:
        return {
            "ok": False,
            "message": "Notion API bilgileri eksik. .env içine NOTION_API_TOKEN ve NOTION_DATABASE_ID eklenmeli."
        }

    url = "https://api.notion.com/v1/pages"

    headers = {
        "Authorization": f"Bearer {notion_api_token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    payload = {
        "parent": {
            "database_id": notion_database_id
        },
        "properties": {
            "Name": {
                "title": [
                    {
                        "text": {
                            "content": title[:100]
                        }
                    }
                ]
            }
        },
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": content[:1900]
                            }
                        }
                    ]
                }
            }
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)

        if response.status_code in [200, 201]:
            data = response.json()
            return {
                "ok": True,
                "message": "Notion sayfası oluşturuldu.",
                "url": data.get("url", "")
            }

        return {
            "ok": False,
            "message": f"Notion hatası: {response.status_code} - {response.text}"
        }

    except Exception as e:
        return {
            "ok": False,
            "message": f"Notion bağlantı hatası: {str(e)}"
        }


def read_notion_database_items(limit=10):
    """
    Notion database içindeki son kayıtları okur.
    """
    notion_api_token = get_env_value("NOTION_API_TOKEN")
    notion_database_id = get_env_value("NOTION_DATABASE_ID")

    if not notion_api_token or not notion_database_id:
        return {
            "ok": False,
            "items": [],
            "message": "Notion API bilgileri eksik."
        }

    url = f"https://api.notion.com/v1/databases/{notion_database_id}/query"

    headers = {
        "Authorization": f"Bearer {notion_api_token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    payload = {
        "page_size": limit
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)

        if response.status_code not in [200, 201]:
            return {
                "ok": False,
                "items": [],
                "message": f"Notion okuma hatası: {response.status_code} - {response.text}"
            }

        data = response.json()
        items = []

        for page in data.get("results", []):
            props = page.get("properties", {})
            title_text = "Başlıksız Kayıt"

            for prop in props.values():
                if prop.get("type") == "title" and prop.get("title"):
                    title_text = prop["title"][0].get("plain_text", "Başlıksız Kayıt")
                    break

            items.append(title_text)

        return {
            "ok": True,
            "items": items,
            "message": "Notion kayıtları okundu."
        }

    except Exception as e:
        return {
            "ok": False,
            "items": [],
            "message": f"Notion bağlantı hatası: {str(e)}"
        }


def save_to_notion(name, phone):
    """
    Kişi bilgisini Notion'a kaydeder.
    Eski main.py içindeki kişi -> Notion mantığını korur.
    """
    notion_token = get_env_value("NOTION_TOKEN") or get_env_value("NOTION_API_TOKEN")
    database_id = get_env_value("NOTION_DATABASE_ID")

    if not notion_token or not database_id:
        print("❌ Notion anahtarları eksik!")
        return False

    url = "https://api.notion.com/v1/pages"

    headers = {
        "Authorization": f"Bearer {notion_token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    data = {
        "parent": {
            "database_id": database_id
        },
        "properties": {
            "Name": {
                "title": [
                    {
                        "text": {
                            "content": name
                        }
                    }
                ]
            },
            "Phone": {
                "rich_text": [
                    {
                        "text": {
                            "content": phone
                        }
                    }
                ]
            }
        }
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=15)

        if response.status_code in [200, 201]:
            print(f"✅ NOTION'A EKLENDİ: {name} - {phone}")
            return True

        print(f"❌ Notion Hatası: {response.text}")
        return False

    except Exception as e:
        print(f"❌ Notion İstek Hatası: {e}")
        return False


def create_trello_card(name, desc="", due=None):
    """
    Trello listesine yeni kart oluşturur.
    .env:
    TRELLO_API_KEY
    TRELLO_API_TOKEN
    TRELLO_LIST_ID
    """
    trello_api_key = get_env_value("TRELLO_API_KEY")
    trello_api_token = get_env_value("TRELLO_API_TOKEN")
    trello_list_id = get_env_value("TRELLO_LIST_ID")

    if not trello_api_key or not trello_api_token or not trello_list_id:
        return {
            "ok": False,
            "message": "Trello API bilgileri eksik. .env içine TRELLO_API_KEY, TRELLO_API_TOKEN ve TRELLO_LIST_ID eklenmeli."
        }

    url = "https://api.trello.com/1/cards"

    params = {
        "key": trello_api_key,
        "token": trello_api_token,
        "idList": trello_list_id,
        "name": name,
        "desc": desc
    }

    if due:
        params["due"] = due

    try:
        response = requests.post(url, params=params, timeout=15)

        if response.status_code in [200, 201]:
            data = response.json()

            return {
                "ok": True,
                "message": "Trello kartı oluşturuldu.",
                "url": data.get("url")
            }

        return {
            "ok": False,
            "message": f"Trello hatası: {response.status_code} - {response.text}"
        }

    except Exception as e:
        return {
            "ok": False,
            "message": f"Trello bağlantı hatası: {str(e)}"
        }


def create_google_calendar_link(title, start_time, end_time, description=""):
    """
    OAuth kullanmadan Google Calendar etkinlik oluşturma linki üretir.
    Bu fonksiyon artık sadece yedek/fallback olarak kullanılır.
    """
    base_url = "https://calendar.google.com/calendar/render?action=TEMPLATE"

    def clean_datetime(dt):
        if not dt:
            return ""
        return dt.replace("-", "").replace(":", "").replace("T", "T")

    start_clean = clean_datetime(start_time)
    end_clean = clean_datetime(end_time)

    params = {
        "text": title,
        "dates": f"{start_clean}/{end_clean}",
        "details": description
    }

    return base_url + "&" + urllib.parse.urlencode(params)


# -----------------------------
# GOOGLE CALENDAR API
# -----------------------------

CALENDAR_TOKEN_PATH = Path(__file__).resolve().parent.parent / "calendar_token.json"
CALENDAR_CREDENTIALS_PATH = Path(__file__).resolve().parent.parent / "credentials.json"
GOOGLE_CALENDAR_SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


def get_google_calendar_service():
    """
    Google Calendar API bağlantısı kurar.
    İlk çalıştırmada tarayıcıdan Google izni ister ve calendar_token.json üretir.
    """
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
    except Exception as e:
        return {
            "ok": False,
            "message": (
                "Google Calendar kütüphaneleri eksik. Terminalde şunu çalıştır: "
                "pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
            ),
            "error": str(e)
        }

    # credentials.json bazen backend/app içinde, bazen backend içinde durabiliyor.
    candidate_paths = [
        Path(__file__).resolve().parent.parent / "credentials.json",
        Path(__file__).resolve().parent / "credentials.json",
    ]
    credentials_path = next((item for item in candidate_paths if item.exists()), None)

    if not credentials_path:
        return {
            "ok": False,
            "message": "credentials.json bulunamadı. backend/app veya backend klasörüne Google OAuth credentials.json koymalısın."
        }

    creds = None

    try:
        if CALENDAR_TOKEN_PATH.exists():
            creds = Credentials.from_authorized_user_file(
                str(CALENDAR_TOKEN_PATH),
                GOOGLE_CALENDAR_SCOPES
            )

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(credentials_path),
                    GOOGLE_CALENDAR_SCOPES
                )
                creds = flow.run_local_server(port=0)

            CALENDAR_TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

        service = build("calendar", "v3", credentials=creds)
        return {"ok": True, "service": service}

    except Exception as e:
        return {
            "ok": False,
            "message": "Google Calendar bağlantısı kurulamadı. Calendar API / OAuth izinlerini kontrol et.",
            "error": str(e)
        }


def normalize_google_datetime(value):
    """
    Google Calendar API için datetime değerini RFC3339 formatına çevirir.
    Frontend genelde 2026-06-21T12:00 gönderiyor; Google API için
    2026-06-21T12:00:00+03:00 formatına tamamlıyoruz.
    """
    value = str(value or "").strip()

    if not value:
        return ""

    # Zaten timezone içeriyorsa olduğu gibi bırak.
    if value.endswith("Z") or re.search(r"[+-]\d{2}:?\d{2}$", value):
        if len(value) == 16:
            value += ":00"
        return value

    # Saniye yoksa ekle: 2026-06-21T12:00 -> 2026-06-21T12:00:00
    if re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$", value):
        value += ":00"

    # Boşlukla gelirse T formatına çevir.
    value = value.replace(" ", "T")

    # Türkiye saat dilimi offset'i.
    offset = os.getenv("GOOGLE_CALENDAR_TIME_OFFSET", "+03:00")
    return value + offset


def create_google_calendar_event(title, start_time, end_time, description=""):
    """
    Google Calendar'a etkinliği doğrudan kaydeder.
    start_time ve end_time örnek format: 2026-06-21T12:00
    """
    service_result = get_google_calendar_service()

    if not service_result.get("ok"):
        return service_result

    if not title or not start_time or not end_time:
        return {
            "ok": False,
            "message": "Başlık, başlangıç ve bitiş tarih/saat bilgileri zorunlu."
        }

    timezone = os.getenv("GOOGLE_CALENDAR_TIMEZONE", "Europe/Istanbul")
    start_rfc3339 = normalize_google_datetime(start_time)
    end_rfc3339 = normalize_google_datetime(end_time)

    try:
        start_dt = datetime.datetime.fromisoformat(start_rfc3339.replace("Z", "+00:00"))
        end_dt = datetime.datetime.fromisoformat(end_rfc3339.replace("Z", "+00:00"))

        if end_dt <= start_dt:
            return {
                "ok": False,
                "message": "Bitiş zamanı başlangıç zamanından sonra olmalı.",
                "error": f"start={start_rfc3339}, end={end_rfc3339}"
            }
    except Exception as e:
        return {
            "ok": False,
            "message": "Tarih/saat formatı Google Calendar için uygun değil.",
            "error": f"start={start_time}, end={end_time}, detay={str(e)}"
        }

    event_body = {
        "summary": str(title),
        "description": str(description or ""),
        "start": {
            "dateTime": start_rfc3339,
            "timeZone": timezone
        },
        "end": {
            "dateTime": end_rfc3339,
            "timeZone": timezone
        }
    }

    try:
        created_event = (
            service_result["service"]
            .events()
            .insert(calendarId="primary", body=event_body)
            .execute()
        )

        return {
            "ok": True,
            "message": "Google Calendar etkinliği doğrudan takvime kaydedildi.",
            "url": created_event.get("htmlLink", ""),
            "id": created_event.get("id", "")
        }

    except Exception as e:
        return {
            "ok": False,
            "message": "Google Calendar etkinliği oluşturulamadı.",
            "error": str(e),
            "sent_payload": event_body
        }


def safe_html(value):
    return html.escape(str(value or ""))


def format_calendar_dt(raw_value, timezone="Europe/Istanbul"):
    """
    Google Calendar date/dateTime alanını kullanıcıya okunabilir hale getirir.
    """
    raw_value = str(raw_value or "").strip()
    if not raw_value:
        return "Saat belirtilmedi"

    # Tüm gün etkinliği: 2026-06-21
    if "T" not in raw_value:
        return raw_value

    try:
        dt = datetime.datetime.fromisoformat(raw_value.replace("Z", "+00:00"))
        try:
            dt = dt.astimezone(ZoneInfo(timezone))
        except Exception:
            pass
        return dt.strftime("%H:%M")
    except Exception:
        return raw_value


def get_google_calendar_events_for_day(date_value=""):
    """
    Google Calendar'dan seçilen günün etkinliklerini okur.
    date_value boşsa bugünün etkinliklerini getirir.
    """
    service_result = get_google_calendar_service()

    if not service_result.get("ok"):
        return service_result

    timezone = os.getenv("GOOGLE_CALENDAR_TIMEZONE", "Europe/Istanbul")

    try:
        tz = ZoneInfo(timezone)
    except Exception:
        tz = datetime.timezone(datetime.timedelta(hours=3))

    try:
        if date_value:
            selected_date = datetime.date.fromisoformat(str(date_value)[:10])
        else:
            selected_date = datetime.datetime.now(tz).date()

        start_dt = datetime.datetime.combine(selected_date, datetime.time.min, tzinfo=tz)
        end_dt = start_dt + datetime.timedelta(days=1)

        events_result = (
            service_result["service"]
            .events()
            .list(
                calendarId="primary",
                timeMin=start_dt.isoformat(),
                timeMax=end_dt.isoformat(),
                singleEvents=True,
                orderBy="startTime"
            )
            .execute()
        )

        items = events_result.get("items", [])
        parsed_events = []

        for item in items:
            start_raw = item.get("start", {}).get("dateTime") or item.get("start", {}).get("date") or ""
            end_raw = item.get("end", {}).get("dateTime") or item.get("end", {}).get("date") or ""
            parsed_events.append({
                "title": item.get("summary", "Başlıksız Etkinlik"),
                "start": format_calendar_dt(start_raw, timezone),
                "end": format_calendar_dt(end_raw, timezone),
                "description": item.get("description", ""),
                "location": item.get("location", "")
            })

        return {
            "ok": True,
            "date": selected_date.isoformat(),
            "events": parsed_events,
            "message": "Google Calendar etkinlikleri okundu."
        }

    except Exception as e:
        return {
            "ok": False,
            "message": "Google Calendar etkinlikleri okunamadı.",
            "error": str(e)
        }


def build_calendar_events_text(events):
    if not events:
        return "Bugün için Google Calendar üzerinde kayıtlı etkinlik bulunamadı."

    lines = []
    for index, event in enumerate(events, start=1):
        title = event.get("title", "Başlıksız Etkinlik")
        start = event.get("start", "")
        end = event.get("end", "")
        location = event.get("location", "")
        description = event.get("description", "")

        line = f"{index}. {start} - {end} | {title}"
        if location:
            line += f" | Konum: {location}"
        if description:
            line += f" | Not: {description[:250]}"
        lines.append(line)

    return "\n".join(lines)


def schedule_meeting_reminder(payload, scheduler):
    """
    Toplantıdan 15 dakika önce bildirim göndermek için scheduler job ekler.
    """
    try:
        meeting_time_raw = payload.get("meetingTime")

        if not meeting_time_raw:
            return {
                "ok": False,
                "message": "Toplantı zamanı boş."
            }

        meeting_time = datetime.datetime.fromisoformat(meeting_time_raw)
        reminder_time = meeting_time - datetime.timedelta(minutes=15)

        meeting_title = payload.get("meetingTitle", "Toplantı")
        reminder_message = (
            payload.get("reminderMessage")
            or f"{meeting_title} toplantısına 15 dakika kaldı."
        )

        channel = payload.get("channel", "telegram")
        notify_email = payload.get("notifyEmail", "")

        scheduler.add_job(
            send_business_notification,
            trigger="date",
            run_date=reminder_time,
            args=[
                channel,
                notify_email,
                f"Toplantı Hatırlatması: {meeting_title}",
                f"⏰ <b>Toplantı Hatırlatması</b>\n\n{reminder_message}"
            ]
        )

        return {
            "ok": True,
            "message": f"Hatırlatma planlandı: {reminder_time.strftime('%Y-%m-%d %H:%M')}"
        }

    except Exception as e:
        return {
            "ok": False,
            "message": f"Hatırlatma planlanamadı: {str(e)}"
        }


def decode_mime_text(value):
    if not value:
        return ""

    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return str(value)


def check_unread_emails(target_sender, user_email, app_password):
    """
    Gmail IMAP üzerinden okunmamış mail kontrol eder.
    """
    try:
        print(f"🔍 {target_sender} adresinden gelen okunmamış mailler kontrol ediliyor...")

        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(user_email, app_password)
        mail.select("inbox")

        if target_sender != "herhangi_biri":
            search_query = f'(UNSEEN FROM "{target_sender}")'
        else:
            search_query = "(UNSEEN)"

        status, messages = mail.search(None, search_query)

        if status != "OK" or not messages[0]:
            return None

        email_ids = messages[0].split()
        latest_email_id = email_ids[-1]

        _, msg_data = mail.fetch(latest_email_id, "(RFC822)")

        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])

                subject = decode_mime_text(msg.get("Subject", "")).strip() or "Konu yok"

                from_raw = msg.get("From", "")
                sender_name_raw, sender_email = parseaddr(from_raw)

                sender_name = decode_mime_text(sender_name_raw).strip()
                sender_email = sender_email.strip()

                if not sender_name:
                    sender_name = sender_email or "Bilinmeyen gönderen"

                body = ""

                if msg.is_multipart():
                    for part in msg.walk():
                        content_type = part.get_content_type()
                        content_disposition = str(part.get("Content-Disposition"))

                        if content_type == "text/plain" and "attachment" not in content_disposition:
                            payload = part.get_payload(decode=True)

                            if payload:
                                charset = part.get_content_charset() or "utf-8"
                                body = payload.decode(charset, errors="ignore")
                                break
                else:
                    payload = msg.get_payload(decode=True)

                    if payload:
                        charset = msg.get_content_charset() or "utf-8"
                        body = payload.decode(charset, errors="ignore")

                return {
                    "sender": sender_name,
                    "sender_email": sender_email,
                    "subject": subject,
                    "body": body.strip()
                }

        return None

    except Exception as e:
        print(f"❌ [Email Bot] Bağlantı Hatası veya Hatalı Şifre: {e}")
        return None



def normalize_business_title(value):
    value = str(value or "")
    replace_map = str.maketrans({
        "ı": "i", "İ": "i", "ğ": "g", "Ğ": "g", "ü": "u", "Ü": "u",
        "ş": "s", "Ş": "s", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c"
    })
    return value.translate(replace_map).lower()


def is_calendar_daily_summary_title(title):
    key = normalize_business_title(title)
    return (
        "bugunku takvimi" in key
        or "gunluk takvim" in key
        or "takvimi ai" in key
        or "calendar summary" in key
    )

def handle_business_tool_action(payload, db: Session, scheduler):
    """
    İş araçları kategorisindeki action'ları çalıştırır.
    Frontend'den gelen title değerine göre işlem yapar.
    """
    title = payload.get("title", "")
    channel = payload.get("channel", "telegram")
    notify_email = payload.get("notifyEmail", "")

    # GOOGLE CALENDAR
    if "Google Calendar'da yeni etkinlik" in title:
        event_title = (
            payload.get("eventTitle")
            or payload.get("calendarTitle")
            or payload.get("titleText")
            or "Yeni Etkinlik"
        )
        start_time = (
            payload.get("startTime")
            or payload.get("calendarStart")
            or payload.get("calendarStartTime")
            or ""
        )
        end_time = (
            payload.get("endTime")
            or payload.get("calendarEnd")
            or payload.get("calendarEndTime")
            or ""
        )
        description = payload.get("description") or payload.get("calendarDescription") or ""

        calendar_result = create_google_calendar_event(
            event_title,
            start_time,
            end_time,
            description
        )

        # API bir sebeple başarısız olursa link fallback'i yine gönderilsin.
        calendar_link = create_google_calendar_link(
            event_title,
            start_time,
            end_time,
            description
        )

        safe_event_title = html.escape(str(event_title or "Yeni Etkinlik"))
        safe_start_time = html.escape(str(start_time or "Belirtilmedi"))
        safe_end_time = html.escape(str(end_time or "Belirtilmedi"))
        safe_calendar_url = html.escape(str(calendar_result.get("url", "")))
        safe_calendar_link = html.escape(str(calendar_link or ""))
        safe_error_message = html.escape(str(calendar_result.get("message", "Bilinmeyen hata")))
        safe_error_detail = html.escape(str(calendar_result.get("error", "")))

        if calendar_result.get("ok"):
            message = f"""
📅 <b>GOOGLE CALENDAR ETKİNLİĞİ OLUŞTURULDU</b>
━━━━━━━━━━━━━━━━━━

<b>Başlık:</b> {safe_event_title}
<b>Başlangıç:</b> {safe_start_time}
<b>Bitiş:</b> {safe_end_time}

✅ <b>Durum:</b> Etkinlik doğrudan Google Calendar'a kaydedildi.

🔗 <b>Takvim Linki:</b>
{safe_calendar_url}
"""
            subject = "Google Calendar Etkinliği Oluşturuldu"
        else:
            message = f"""
⚠️ <b>Google Calendar otomatik kayıt başarısız oldu</b>
━━━━━━━━━━━━━━━━━━

<b>Başlık:</b> {safe_event_title}
<b>Başlangıç:</b> {safe_start_time}
<b>Bitiş:</b> {safe_end_time}

<b>Hata:</b> {safe_error_message}
{safe_error_detail}

Yedek olarak Google Calendar'a eklemek için:
{safe_calendar_link}
"""
            subject = "Google Calendar Etkinlik Hatası"

        send_business_notification(
            channel,
            notify_email,
            subject,
            message
        )

        return {
            "message": calendar_result.get("message", "Google Calendar işlemi tamamlandı."),
            "ok": calendar_result.get("ok", False),
            "url": calendar_result.get("url", calendar_link),
            "fallback_link": calendar_link
        }

    if is_calendar_daily_summary_title(title):
        # Öncelik: Google Calendar'dan gerçek etkinlikleri çek.
        # Frontend tarih göndermezse bugünün takvimini okur.
        summary_date = (
            payload.get("summaryDate")
            or payload.get("calendarDate")
            or payload.get("date")
            or ""
        )

        calendar_result = get_google_calendar_events_for_day(summary_date)

        if calendar_result.get("ok"):
            events = calendar_result.get("events", [])
            calendar_text = build_calendar_events_text(events)
            selected_date = calendar_result.get("date", "Bugün")

            prompt = f"""
Aşağıdaki Google Calendar etkinliklerini profesyonel, kısa ve uygulanabilir bir günlük plana çevir.
Yanıtı Türkçe yaz. Markdown yıldızı kullanma. Gereksiz uzun yazma.
Şunları mutlaka belirt:
- Günün yoğunluk seviyesi
- Saat sırasına göre yapılacaklar
- Öncelikli işler
- Kısa öneri

Tarih: {selected_date}
Google Calendar etkinlikleri:
{calendar_text}
"""

            summary = ask_gemini(prompt)
            summary = str(summary or "").replace("**", "").replace("*", "").replace("###", "").strip()

            safe_date = safe_html(selected_date)
            safe_calendar_text = safe_html(calendar_text)
            safe_summary = safe_html(summary)

            message = f"""
📅 <b>GOOGLE CALENDAR GÜNLÜK ÖZETİ</b>
━━━━━━━━━━━━━━━━━━

<b>Tarih:</b> {safe_date}

<b>Takvimdeki Etkinlikler:</b>
{safe_calendar_text}

<b>AI Özeti:</b>
{safe_summary}
"""

            send_business_notification(
                channel,
                notify_email,
                "Google Calendar Günlük Özeti",
                message
            )

            return {
                "message": "Google Calendar etkinlikleri okunup AI ile özetlendi.",
                "ok": True
            }

        # Google Calendar okunamazsa eski manuel metin mantığı yedek çalışsın.
        calendar_text = payload.get("calendarText", "") or payload.get("calendar_text", "") or payload.get("text", "")
        if not str(calendar_text).strip():
            safe_error = safe_html(calendar_result.get("message", "Google Calendar okunamadı."))
            safe_detail = safe_html(calendar_result.get("error", ""))
            message = f"""
⚠️ <b>Google Calendar özeti oluşturulamadı</b>
━━━━━━━━━━━━━━━━━━

<b>Hata:</b> {safe_error}
{safe_detail}

Takvim özeti için önce Google Calendar'a etkinlik kaydetmeyi dene.
"""
            send_business_notification(channel, notify_email, "Google Calendar Özeti Hatası", message)
            return {"message": calendar_result.get("message", "Google Calendar okunamadı."), "ok": False}

        prompt = f"""
Aşağıdaki günlük takvim listesini profesyonel, kısa ve uygulanabilir bir günlük plana çevir.
Önemli saatleri, yoğunluk seviyesini ve öncelikleri belirt.

Takvim:
{calendar_text}
"""

        summary = ask_gemini(prompt)
        summary = str(summary or "").replace("**", "").replace("*", "").replace("###", "").strip()

        message = f"""
📅 <b>Günlük Takvim Özeti</b>

{safe_html(summary)}
"""

        send_business_notification(
            channel,
            notify_email,
            "Günlük Takvim Özeti",
            message
        )

        return {
            "message": "Takvim özeti oluşturuldu.",
            "ok": True
        }

    if "Toplantıdan 15 dakika" in title:
        result = schedule_meeting_reminder(payload, scheduler)

        send_business_notification(
            channel,
            notify_email,
            "Toplantı Hatırlatması Kuruldu",
            f"⏰ {result['message']}"
        )

        return {
            "message": result["message"]
        }

    # GMAIL
    if "Yeni e-postaları AI" in title:
        gmail_address = payload.get("gmailAddress", "")
        gmail_password = payload.get("gmailPassword", "")
        target_sender = payload.get("targetSender", "herhangi_biri")

        rule = Rule(
            trigger=f"email_from_{target_sender}",
            action=f"chatgpt_email_{channel}_{gmail_address}_{gmail_password}"
        )

        db.add(rule)
        db.commit()

        return {
            "message": "Gmail AI özetleme kuralı aktifleştirildi."
        }

    if "Belirli göndericiden" in title:
        gmail_address = payload.get("gmailAddress", "")
        gmail_password = payload.get("gmailPassword", "")
        target_sender = payload.get("targetSender", "herhangi_biri")

        rule = Rule(
            trigger=f"email_from_{target_sender}",
            action=f"gmail_to_notion|{channel}|{gmail_address}|{gmail_password}"
        )

        db.add(rule)
        db.commit()

        return {
            "message": "Gmail → Notion kuralı aktifleştirildi."
        }

    if "Önemli e-postaları Trello" in title:
        gmail_address = payload.get("gmailAddress", "")
        gmail_password = payload.get("gmailPassword", "")
        target_sender = payload.get("targetSender", "herhangi_biri")
        keyword = payload.get("keyword", "urgent")

        rule = Rule(
            trigger=f"email_from_{target_sender}|keyword_{keyword}",
            action=f"gmail_to_trello|{channel}|{gmail_address}|{gmail_password}"
        )

        db.add(rule)
        db.commit()

        return {
            "message": "Gmail → Trello kuralı aktifleştirildi."
        }

    # NOTION
    if "AI çıktısını Notion" in title:
        notion_title = payload.get("notionTitle", "AI Çıktısı")
        notion_content = payload.get("notionContent", "")

        result = create_notion_page(notion_title, notion_content)

        send_business_notification(
            channel,
            notify_email,
            "Notion Kaydı",
            f"📝 <b>Notion Kaydı</b>\n\n{result['message']}"
        )

        return {
            "message": result["message"]
        }

    if "Yeni görevleri Notion" in title:
        task_title = payload.get("taskTitle", "Yeni Görev")
        task_description = payload.get("taskDescription", "")
        task_status = payload.get("taskStatus", "To Do")

        content = f"""
Durum: {task_status}

Açıklama:
{task_description}
"""

        result = create_notion_page(f"Görev: {task_title}", content)

        send_business_notification(
            channel,
            notify_email,
            "Notion Görev Kaydı",
            f"✅ <b>Notion Görev Kaydı</b>\n\n{result['message']}"
        )

        return {
            "message": result["message"]
        }

    if "Notion görevlerini günlük" in title:
        summary_time = payload.get("summaryTime", "09:00")

        rule = Rule(
            trigger=f"notion_daily_summary_{summary_time}",
            action=f"notion_daily_summary|{channel}|{notify_email}"
        )

        db.add(rule)
        db.commit()

        return {
            "message": "Notion günlük özet kuralı aktifleştirildi."
        }

    # TRELLO
    if "Yeni Trello kartı oluştur" in title:
        card_title = payload.get("cardTitle", "Yeni Trello Kartı")
        card_description = payload.get("cardDescription", "")
        card_due_date = payload.get("cardDueDate", "")

        result = create_trello_card(
            card_title,
            card_description,
            card_due_date
        )

        send_business_notification(
            channel,
            notify_email,
            "Trello Kartı",
            f"🧩 <b>Trello Kartı</b>\n\n{result['message']}\n{result.get('url', '')}"
        )

        return {
            "message": result["message"],
            "url": result.get("url", "")
        }

    if "Trello kartı tamamlanınca" in title:
        completed_title = payload.get("completedCardTitle", "Tamamlanan Trello Kartı")
        completed_desc = payload.get("completedCardDescription", "")

        content = f"""
Trello kartı tamamlandı.

Kart:
{completed_title}

Açıklama:
{completed_desc}
"""

        result = create_notion_page(f"Tamamlandı: {completed_title}", content)

        notion_url = result.get("url", "")

        message = f"""
✅ <b>TRELLO KARTI NOTION'A KAYDEDİLDİ</b>
━━━━━━━━━━━━━━━━━━━━

📌 <b>Kart başlığı:</b> {completed_title}
📝 <b>Durum:</b> {result['message']}

🔗 <b>Notion sayfası:</b>
{notion_url if notion_url else "Notion linki alınamadı."}

🤖 <b>Mini IFTTT bildirimi:</b>
Tamamlanan Trello kartı otomatik olarak Notion'a aktarıldı.
"""

        send_business_notification(
            channel,
            notify_email,
            "Trello → Notion",
            message
        )

        return {
            "message": result["message"]
        }

    if "Yeni Trello kartı atanırsa" in title:
        assigned_person = payload.get("assignedPerson", "Kullanıcı")
        assigned_card = payload.get("assignedCardTitle", "Yeni Kart")
        assigned_priority = payload.get("assignedPriority", "Normal")
        trello_board_url = get_env_value("TRELLO_BOARD_URL") or "Trello pano linki .env içinde tanımlı değil."
        now_text = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")

        message = f"""
🧩 <b>YENİ TRELLO GÖREV ATAMASI</b>
━━━━━━━━━━━━━━━━━━━━

👤 <b>Atanan kişi:</b> {assigned_person}
📌 <b>Kart başlığı:</b> {assigned_card}
⚡ <b>Öncelik:</b> {assigned_priority}
🕒 <b>Bildirim zamanı:</b> {now_text}

📍 <b>Durum:</b>
Yeni bir Trello görevi atandı ve takip edilmesi gerekiyor.

🔗 <b>Trello panosu:</b>
{trello_board_url}

✅ <b>Yapılacak işlem:</b>
Trello panosunda ilgili kartı kontrol et, görev detaylarını incele ve süreci başlat.

🤖 <b>Mini IFTTT bildirimi:</b>
Bu atama otomasyon sistemi tarafından algılandı ve Telegram üzerinden iletildi.
"""

        send_business_notification(
            channel,
            notify_email,
            "Yeni Trello Görev Ataması",
            message
        )

        return {
            "message": "Profesyonel Trello atama bildirimi gönderildi."
        }

    return {
        "message": "İş aracı aksiyonu tanınmadı."
    }


def get_business_tools_services():
    return [
        {
            "id": "google_calendar",
            "name": "Google Calendar",
            "category": "İş araçları",
            "description": "Etkinlik linki oluşturma, günlük takvim özeti ve toplantı hatırlatması.",
            "triggers": [
                "calendar_text_submitted",
                "meeting_time_selected"
            ],
            "actions": [
                "create_calendar_link",
                "summarize_calendar",
                "schedule_meeting_reminder"
            ]
        },
        {
            "id": "gmail",
            "name": "Gmail",
            "category": "İş araçları",
            "description": "Yeni e-postaları AI ile özetler, Notion veya Trello'ya aktarır.",
            "triggers": [
                "new_unread_email",
                "email_from_sender",
                "important_email_detected"
            ],
            "actions": [
                "summarize_email_with_ai",
                "gmail_to_notion",
                "gmail_to_trello"
            ]
        },
        {
            "id": "notion",
            "name": "Notion",
            "category": "İş araçları",
            "description": "AI çıktısı, görev veya günlük özetleri Notion'a kaydeder.",
            "triggers": [
                "ai_output_created",
                "new_task_created",
                "daily_summary_time"
            ],
            "actions": [
                "create_notion_page",
                "read_notion_database_items",
                "save_to_notion"
            ]
        },
        {
            "id": "trello",
            "name": "Trello",
            "category": "İş araçları",
            "description": "Yeni Trello kartı oluşturur ve görev bildirimleri gönderir.",
            "triggers": [
                "new_task",
                "card_completed",
                "card_assigned"
            ],
            "actions": [
                "create_trello_card",
                "send_trello_notification"
            ]
        }
    ]
