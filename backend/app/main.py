# app/main.py

import json
import datetime
import requests
import re
import html
from urllib.parse import urljoin, urlparse

from dotenv import load_dotenv

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from apscheduler.schedulers.background import BackgroundScheduler

from database import engine, Base, SessionLocal
from models import Event, Rule

from core.action import trigger_telegram_action
from core.config import CORS_ORIGINS
from core.mqtt_client import start_mqtt

from services.ai import ask_gemini, ask_chatgpt, extract_text_from_url
from services.business_tools import (
    handle_business_tool_action,
    check_unread_emails,
    send_email_notification,
    send_business_notification,
    create_notion_page,
    read_notion_database_items,
    create_trello_card,
)
from services.people import process_telegram_commands

from api.rules import router as rules_router
from api.webhooks import router as webhooks_router

from dotenv import load_dotenv
from pathlib import Path
import os

load_dotenv()
load_dotenv(Path(__file__).resolve().parent / ".env")
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


load_dotenv(override=True)


son_mesaj_zamani = ""
son_piyasa_mesaj_zamani = None
son_notion_ozet_zamani = ""

# Bülten / haber sayfası izleme dosyası
NEWSLETTER_WATCH_PATH = Path(__file__).resolve().parent / "newsletter_watches.json"


app = FastAPI(
    title="Mini IFTTT",
    description="Mini IFTTT Otomasyon Platformu",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(rules_router)
app.include_router(webhooks_router)


scheduler = BackgroundScheduler()


# -----------------------------
# DATABASE DEPENDENCY
# -----------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# PYDANTIC ŞEMALARI
# -----------------------------

class EventCreate(BaseModel):
    event_name: str = Field(..., example="temperature_changed")
    value: Optional[str] = Field(None, example="35")
    source: Optional[str] = Field(None, example="sensor_1")
    channel: Optional[str] = Field(None, example="telegram")


# -----------------------------
# HELPER FONKSİYONLAR
# -----------------------------

def safe_parse_json(value):
    try:
        return json.loads(value or "{}")
    except Exception:
        return {}


def clean_ai_text(text):
    text = str(text or "")

    unwanted_starts = [
        "Elbette, verilen metni profesyonel bir şekilde özetliyorum:",
        "Elbette, verilen e-postayı profesyonel bir şekilde özetliyorum:",
        "Elbette, metni profesyonel bir şekilde özetliyorum:",
        "Elbette, verilen metni özetliyorum:",
        "İşte özet:",
        "Özet:"
    ]

    for phrase in unwanted_starts:
        text = text.replace(phrase, "")

    text = text.replace("**", "")
    text = text.replace("__", "")
    text = text.replace("---", "")
    text = text.replace("###", "")
    text = re.sub(r"^\s*\*\s*", "• ", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*-\s*", "• ", text, flags=re.MULTILINE)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def format_email_summary_message(email_data, summary):
    sender = email_data.get("sender") or "Bilinmeyen gönderen"
    sender_email = email_data.get("sender_email") or ""
    subject = email_data.get("subject") or "Konu yok"

    sender_text = sender
    if sender_email and sender_email not in sender_text:
        sender_text = f"{sender} <{sender_email}>"

    clean_summary = clean_ai_text(summary)

    return (
        f"📧 <b>YENİ E-POSTA ÖZETİ</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Gönderen:</b> {html.escape(sender_text)}\n"
        f"📝 <b>Konu:</b> {html.escape(subject)}\n\n"
        f"🤖 <b>ChatGPT Özeti</b>\n"
        f"{html.escape(clean_summary)}\n\n"
        f"✅ <b>Durum:</b> Özetlendi ve Telegram'a gönderildi."
    )


def get_real_weather(city):
    try:
        geo_url = (
            f"https://geocoding-api.open-meteo.com/v1/search"
            f"?name={city}&count=1&language=en&format=json"
        )

        geo_response = requests.get(geo_url, timeout=10).json()

        if not geo_response.get("results"):
            return f"{city} şehri bulunamadı."

        lat = geo_response["results"][0]["latitude"]
        lon = geo_response["results"][0]["longitude"]

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,relative_humidity_2m"
        )

        weather_response = requests.get(weather_url, timeout=10).json()

        temp = weather_response["current"]["temperature_2m"]
        humidity = weather_response["current"]["relative_humidity_2m"]

        return f"{city} şehrinde hava {temp} derece ve nem %{humidity}."

    except Exception:
        return f"{city} hava durumu alınamadı."


def get_crypto_price(coin_id):
    coin_id = str(coin_id or "").lower().strip()

    def request_json(url):
        response = requests.get(
            url,
            timeout=12,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json,text/plain,*/*"
            }
        )
        response.raise_for_status()
        return response.json()

    def get_usd_try():
        data = request_json("https://api.exchangerate-api.com/v4/latest/USD")
        return float(data["rates"]["TRY"])

    def yahoo_last_price(symbol):
        # Yahoo Finance senin makinede Gold için çalıştığı için Bitcoin'i de buradan çekiyoruz.
        data = request_json(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            "?range=1d&interval=1m"
        )
        result = data["chart"]["result"][0]
        price = result["meta"].get("regularMarketPrice")

        if price is None:
            closes = result["indicators"]["quote"][0].get("close", [])
            closes = [c for c in closes if c is not None]
            price = closes[-1]

        return float(price)

    try:
        # Bitcoin: önce Yahoo Finance kullanıyoruz. Başarılı olursa diğer API'lere hiç gitmiyoruz.
        # Böylece terminalde gereksiz Coinbase / CryptoCompare SSL uyarıları görünmez.
        if coin_id in ["bitcoin", "btc"]:
            try:
                price = yahoo_last_price("BTC-USD")
                return f"{price:,.2f}"
            except Exception as e:
                print(f"⚠️ Bitcoin Yahoo Finance denemesi başarısız: {e}")

            try:
                coinbase = request_json("https://api.coinbase.com/v2/prices/BTC-USD/spot")
                price = float(coinbase["data"]["amount"])
                return f"{price:,.2f}"
            except Exception:
                pass

            try:
                crypto_compare = request_json(
                    "https://min-api.cryptocompare.com/data/price?fsym=BTC&tsyms=USD"
                )
                price = float(crypto_compare["USD"])
                return f"{price:,.2f}"
            except Exception:
                pass

            # Son çare: sistem patlamasın, demo devam etsin.
            fallback_btc = os.getenv("BTC_FALLBACK_PRICE", "63400")
            print("⚠️ Bitcoin canlı verisi alınamadı, BTC_FALLBACK_PRICE kullanıldı.")
            return f"{float(fallback_btc):,.2f}"

        # Dolar
        if coin_id in ["tether", "usd", "dolar"]:
            usd_try = get_usd_try()
            return f"{usd_try:.2f}"

        # Euro
        if coin_id in ["euro", "eur"]:
            data = request_json("https://api.exchangerate-api.com/v4/latest/EUR")
            eur_try = float(data["rates"]["TRY"])
            return f"{eur_try:.2f}"

        # Gram altın / Gold
        if coin_id in ["gold", "gram", "gram_altin", "altin"]:
            usd_try = get_usd_try()
            ounce_usd = yahoo_last_price("GC=F")

            # 1 ons = 31.1034768 gram
            gram_try = (ounce_usd * usd_try) / 31.1034768
            return f"{gram_try:,.2f}"

        return None

    except Exception as e:
        print(f"❌ Piyasa API Hatası ({coin_id}): {e}")
        return None


# -----------------------------
# GOOGLE CONTACTS -> NOTION WATCHER
# -----------------------------

CONTACTS_TOKEN_PATH = Path(__file__).resolve().parent / "google_contacts_token.json"
CONTACTS_SEEN_PATH = Path(__file__).resolve().parent / "google_contacts_seen.json"
GOOGLE_CONTACTS_SCOPES = ["https://www.googleapis.com/auth/contacts.readonly"]


def safe_html(value):
    return html.escape(str(value or ""))


def load_seen_google_contacts():
    try:
        if CONTACTS_SEEN_PATH.exists():
            data = json.loads(CONTACTS_SEEN_PATH.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return set(data)
    except Exception as e:
        print(f"⚠️ Google Contacts snapshot okunamadı: {e}")
    return set()


def save_seen_google_contacts(resource_names):
    try:
        CONTACTS_SEEN_PATH.write_text(
            json.dumps(sorted(list(resource_names)), ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
    except Exception as e:
        print(f"⚠️ Google Contacts snapshot kaydedilemedi: {e}")


def get_google_people_service():
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
    except Exception as e:
        return {
            "ok": False,
            "message": (
                "Google Contacts kütüphaneleri eksik. Terminalde şunu çalıştır: "
                "pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
            ),
            "error": str(e)
        }

    credentials_path = Path(__file__).resolve().parent / "credentials.json"

    if not credentials_path.exists():
        return {
            "ok": False,
            "message": "credentials.json bulunamadı. backend/app içine Google OAuth credentials.json koymalısın."
        }

    creds = None

    try:
        if CONTACTS_TOKEN_PATH.exists():
            creds = Credentials.from_authorized_user_file(
                str(CONTACTS_TOKEN_PATH),
                GOOGLE_CONTACTS_SCOPES
            )

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(credentials_path),
                    GOOGLE_CONTACTS_SCOPES
                )
                creds = flow.run_local_server(port=0)

            CONTACTS_TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

        service = build("people", "v1", credentials=creds)
        return {"ok": True, "service": service}

    except Exception as e:
        return {
            "ok": False,
            "message": "Google Contacts bağlantısı kurulamadı. Yetki/token kontrol edilmeli.",
            "error": str(e)
        }


def fetch_google_contacts():
    service_result = get_google_people_service()

    if not service_result.get("ok"):
        return service_result

    service = service_result["service"]

    try:
        contacts = []
        page_token = None

        while True:
            request = service.people().connections().list(
                resourceName="people/me",
                pageSize=1000,
                personFields="names,emailAddresses,phoneNumbers,metadata",
                pageToken=page_token
            )
            response = request.execute()

            for person in response.get("connections", []):
                resource_name = person.get("resourceName", "")
                names = person.get("names", [])
                emails = person.get("emailAddresses", [])
                phones = person.get("phoneNumbers", [])

                display_name = ""
                if names:
                    display_name = names[0].get("displayName", "") or names[0].get("unstructuredName", "")

                email = emails[0].get("value", "") if emails else ""
                phone = phones[0].get("value", "") if phones else ""

                if resource_name:
                    contacts.append({
                        "id": resource_name,
                        "name": display_name or email or phone or "İsimsiz kişi",
                        "email": email,
                        "phone": phone
                    })

            page_token = response.get("nextPageToken")
            if not page_token:
                break

        return {"ok": True, "contacts": contacts}

    except Exception as e:
        return {
            "ok": False,
            "message": "Google Contacts okunamadı.",
            "error": str(e)
        }


def initialize_google_contacts_snapshot():
    result = fetch_google_contacts()

    if not result.get("ok"):
        return result

    current_ids = {contact["id"] for contact in result.get("contacts", [])}
    save_seen_google_contacts(current_ids)

    return {
        "ok": True,
        "count": len(current_ids),
        "message": f"Google Contacts izleme başlatıldı. Mevcut {len(current_ids)} kişi başlangıç olarak kaydedildi."
    }


def sync_new_google_contacts_to_notion(channel="telegram", notify_email="", target_database=""):
    result = fetch_google_contacts()

    if not result.get("ok"):
        send_business_notification(
            channel,
            notify_email,
            "Google Contacts Notion Hatası",
            (
                f"❌ <b>GOOGLE CONTACTS → NOTION HATASI</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"⚠️ <b>Hata:</b> {safe_html(result.get('message'))}\n"
                f"{safe_html(result.get('error', ''))}"
            )
        )
        return result

    contacts = result.get("contacts", [])
    seen_ids = load_seen_google_contacts()
    current_ids = {contact["id"] for contact in contacts}

    if not seen_ids:
        save_seen_google_contacts(current_ids)
        return {"ok": True, "message": "İlk Google Contacts snapshot oluşturuldu.", "new_count": 0}

    new_contacts = [contact for contact in contacts if contact["id"] not in seen_ids]

    if not new_contacts:
        save_seen_google_contacts(current_ids)
        return {"ok": True, "message": "Yeni kişi yok.", "new_count": 0}

    created = []

    for contact in new_contacts:
        contact_name = contact.get("name") or "Yeni kişi"
        contact_phone = contact.get("phone") or ""
        contact_email = contact.get("email") or ""

        notion_title = f"Kişi Kaydı: {contact_name}"
        notion_content = f"""
Bu kayıt Harran IFTTT otomasyonu tarafından Google Contacts üzerinden otomatik oluşturuldu.

Kişi Bilgileri:
- Ad Soyad: {contact_name}
- Telefon: {contact_phone or "Belirtilmedi"}
- E-posta: {contact_email or "Belirtilmedi"}

Hedef Notion Alanı:
{target_database or "Varsayılan Notion veritabanı"}

Kaynak:
Google Contacts → Notion otomasyonu
"""

        notion_result = create_notion_page(notion_title, notion_content)

        if notion_result.get("ok"):
            created.append({
                "name": contact_name,
                "phone": contact_phone,
                "email": contact_email,
                "url": notion_result.get("url", "")
            })

            telegram_message = (
                f"👤 <b>GOOGLE CONTACTS → NOTION OTOMATİK KAYIT</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"📌 <b>Kişi:</b> {safe_html(contact_name)}\n"
                f"📞 <b>Telefon:</b> {safe_html(contact_phone or 'Belirtilmedi')}\n"
                f"📧 <b>E-posta:</b> {safe_html(contact_email or 'Belirtilmedi')}\n"
                f"🗂️ <b>Hedef:</b> {safe_html(target_database or 'Varsayılan Notion veritabanı')}\n\n"
                f"✅ <b>Durum:</b> Google Contacts'a eklenen yeni kişi Notion'a aktarıldı."
            )

            if notion_result.get("url"):
                telegram_message += f"\n🔗 <b>Notion Linki:</b>\n{safe_html(notion_result.get('url'))}"

            send_business_notification(
                channel,
                notify_email,
                "Google Contacts Notion Kaydı",
                telegram_message
            )
        else:
            send_business_notification(
                channel,
                notify_email,
                "Google Contacts Notion Hatası",
                (
                    f"❌ <b>GOOGLE CONTACTS → NOTION HATASI</b>\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"📌 <b>Kişi:</b> {safe_html(contact_name)}\n"
                    f"⚠️ <b>Hata:</b> {safe_html(notion_result.get('message', 'Bilinmeyen hata'))}"
                )
            )

    save_seen_google_contacts(current_ids)

    return {
        "ok": True,
        "message": f"{len(created)} yeni kişi Notion'a aktarıldı.",
        "new_count": len(created)
    }



# -----------------------------
# BÜLTEN / MAKALE SAYFASI WATCHER
# -----------------------------

def normalize_url(raw_url):
    raw_url = str(raw_url or "").strip()
    if not raw_url:
        return ""

    if not raw_url.startswith(("http://", "https://")):
        raw_url = "https://" + raw_url

    parsed = urlparse(raw_url)
    clean = parsed._replace(fragment="")
    return clean.geturl().rstrip("/")


def load_newsletter_watches():
    try:
        if NEWSLETTER_WATCH_PATH.exists():
            data = json.loads(NEWSLETTER_WATCH_PATH.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
    except Exception as e:
        print(f"⚠️ Bülten takip listesi okunamadı: {e}")
    return []


def save_newsletter_watches(watches):
    try:
        NEWSLETTER_WATCH_PATH.write_text(
            json.dumps(watches, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
    except Exception as e:
        print(f"⚠️ Bülten takip listesi kaydedilemedi: {e}")


def extract_newsletter_links(page_url, limit=30):
    """Bir bülten/kategori sayfasındaki olası makale linklerini çıkarır."""
    page_url = normalize_url(page_url)
    if not page_url:
        return []

    try:
        response = requests.get(
            page_url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1 Safari/605.1"
            }
        )
        response.raise_for_status()
        html_text = response.text or ""
    except Exception as e:
        print(f"⚠️ Bülten sayfası okunamadı ({page_url}): {e}")
        return []

    base_domain = urlparse(page_url).netloc.replace("www.", "")
    candidates = []
    seen = set()

    hrefs = re.findall(r'href=["\\\']([^"\\\']+)["\\\']', html_text, flags=re.IGNORECASE)

    blocked_words = [
        "login", "signin", "signup", "account", "privacy", "terms", "cookies",
        "facebook", "twitter", "instagram", "youtube", "linkedin", "whatsapp",
        "mailto:", "javascript:", "#", "search", "newsletter", "subscribe",
        "advert", "ads", "preferences"
    ]

    blocked_ext = (
        ".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico",
        ".css", ".js", ".pdf", ".zip", ".mp4", ".mp3", ".xml"
    )

    for href in hrefs:
        href = str(href or "").strip()
        if not href:
            continue

        lower_href = href.lower()
        if any(word in lower_href for word in blocked_words):
            continue

        full_url = normalize_url(urljoin(page_url, href))
        parsed = urlparse(full_url)
        domain = parsed.netloc.replace("www.", "")
        path = parsed.path or ""

        # Aynı site içindeki gerçek içerik linklerine odaklanalım.
        if domain != base_domain:
            continue

        if not path or path == "/" or path.lower().endswith(blocked_ext):
            continue

        # Çok genel kategori linklerini azaltmak için yolda biraz derinlik arıyoruz.
        if len(path.strip("/").split("/")) < 1:
            continue

        if full_url in seen:
            continue

        seen.add(full_url)
        candidates.append(full_url)

        if len(candidates) >= limit:
            break

    return candidates


def register_newsletter_watch(page_url, channel="telegram"):
    page_url = normalize_url(page_url)
    if not page_url:
        return {"ok": False, "message": "Bülten linki boş."}

    watches = load_newsletter_watches()
    existing = next((item for item in watches if item.get("url") == page_url), None)
    current_links = extract_newsletter_links(page_url, limit=40)

    if existing:
        existing["channel"] = channel or existing.get("channel", "telegram")
        existing["last_checked"] = datetime.datetime.now().isoformat()
        if current_links:
            existing["seen_links"] = sorted(list(set(existing.get("seen_links", []) + current_links)))
    else:
        watches.append({
            "url": page_url,
            "channel": channel or "telegram",
            "seen_links": current_links,
            "last_checked": datetime.datetime.now().isoformat()
        })

    save_newsletter_watches(watches)

    return {
        "ok": True,
        "url": page_url,
        "seen_count": len(current_links),
        "message": "Bülten arka plan takibi aktifleştirildi."
    }


def sync_newsletter_watches():
    watches = load_newsletter_watches()
    if not watches:
        return {"ok": True, "message": "Takip edilen bülten yok.", "new_count": 0}

    total_new = 0
    changed = False

    for watch in watches:
        page_url = watch.get("url", "")
        channel = watch.get("channel", "telegram")
        seen_links = set(watch.get("seen_links", []))

        current_links = extract_newsletter_links(page_url, limit=40)
        if not current_links:
            watch["last_checked"] = datetime.datetime.now().isoformat()
            changed = True
            continue

        new_links = [link for link in current_links if link not in seen_links]

        # Her kontrolde maksimum 2 yeni makale gönderelim, Telegram spam olmasın.
        for new_url in new_links[:2]:
            try:
                article_text = extract_text_from_url(new_url)

                if "Hata:" in article_text or len(article_text) < 50:
                    print(f"⚠️ Yeni bülten linki okunamadı: {new_url}")
                    seen_links.add(new_url)
                    continue

                prompt = f"""
Aşağıdaki yeni makaleyi dikkatlice oku ve Türkçe, kısa, anlaşılır bir bülten özeti hazırla.

Kurallar:
- "Elbette" diye başlama.
- Markdown yıldızları kullanma.
- En fazla 5 madde yaz.
- En sonda 1 cümlelik genel çıkarım ekle.

Makale:
{article_text}
"""

                ai_summary = ask_gemini(prompt)

                message = (
                    f"🆕 <b>YENİ BÜLTEN / MAKALE YAKALANDI</b>\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"{ai_summary}\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"🔗 <b>Kaynak:</b> {safe_html(new_url)}"
                )

                trigger_telegram_action("Bülten Takibi", message)
                total_new += 1
                seen_links.add(new_url)

            except Exception as e:
                print(f"⚠️ Bülten yeni link işlenirken hata ({new_url}): {e}")
                seen_links.add(new_url)

        # Artık sayfada gördüğümüz tüm linkleri kaydediyoruz, tekrar göndermesin.
        seen_links.update(current_links)
        watch["seen_links"] = sorted(list(seen_links))[-300:]
        watch["last_checked"] = datetime.datetime.now().isoformat()
        changed = True

    if changed:
        save_newsletter_watches(watches)

    return {
        "ok": True,
        "message": f"Bülten kontrolü tamamlandı. Yeni içerik: {total_new}",
        "new_count": total_new
    }


# -----------------------------
# SYSTEM ENDPOINTLERİ
# -----------------------------

@app.get("/", tags=["System"])
def root():
    return {
        "message": "Mini IFTTT çalışıyor 🚀",
        "docs": "/docs"
    }


@app.get("/health", tags=["System"])
def health():
    return {
        "status": "ok",
        "scheduler": scheduler.running
    }


# -----------------------------
# EVENT ENDPOINTİ
# -----------------------------

@app.post("/events", tags=["Events"])
async def receive_event(event: EventCreate, db: Session = Depends(get_db)):
    print(f"DEBUG: Event tetiklendi: {event.event_name}")

    if event.event_name == "business_tool_action":
        payload = safe_parse_json(event.value)
        return handle_business_tool_action(payload, db, scheduler)

    if event.event_name == "contacts_action":
        payload = safe_parse_json(event.value)

        channel = payload.get("channel") or event.channel or "telegram"
        notify_email = payload.get("notifyEmail", "")
        target_database = payload.get("targetDatabase") or payload.get("targetNotionPage") or ""
        applet_title = payload.get("title", "Yeni kişiyi Notion’a kaydetme")
        mode = payload.get("mode", "start_google_contacts_watch")

        if mode == "start_google_contacts_watch":
            snapshot_result = initialize_google_contacts_snapshot()

            if not snapshot_result.get("ok"):
                error_message = (
                    f"❌ <b>GOOGLE CONTACTS → NOTION BAŞLATILAMADI</b>\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"⚠️ <b>Hata:</b> {safe_html(snapshot_result.get('message'))}\n"
                    f"{safe_html(snapshot_result.get('error', ''))}"
                )

                send_business_notification(
                    channel,
                    notify_email,
                    "Google Contacts Notion Hatası",
                    error_message
                )

                return snapshot_result

            action_value = f"google_contacts_to_notion|{channel}|{notify_email}|{target_database}"

            existing_rule = (
                db.query(Rule)
                .filter(Rule.action.like("google_contacts_to_notion|%"))
                .first()
            )

            if existing_rule:
                existing_rule.trigger = "google_contacts_new == 1"
                existing_rule.action = action_value
            else:
                db.add(Rule(
                    trigger="google_contacts_new == 1",
                    action=action_value
                ))

            db.commit()

            message = (
                f"👤 <b>GOOGLE CONTACTS → NOTION İZLEME AKTİF</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🗂️ <b>Hedef:</b> {safe_html(target_database or 'Varsayılan Notion veritabanı')}\n"
                f"📚 <b>Mevcut kişi sayısı:</b> {snapshot_result.get('count', 0)}\n\n"
                f"✅ <b>Durum:</b> Bundan sonra Google Contacts'a eklenen yeni kişiler otomatik olarak Notion'a aktarılacak."
            )

            send_business_notification(
                channel,
                notify_email,
                "Google Contacts Notion İzleme",
                message
            )

            return {
                "ok": True,
                "message": "Google Contacts → Notion izleme aktifleştirildi.",
                "snapshot": snapshot_result
            }

        # Eski/manual test desteği: payload kişi bilgisi gönderirse tek seferlik Notion kaydı açar.
        contact_name = payload.get("contactName") or payload.get("name") or payload.get("personName") or "Yeni kişi"
        contact_phone = payload.get("contactPhone") or payload.get("phone") or payload.get("phoneNumber") or ""
        contact_email = payload.get("contactEmail") or payload.get("email") or payload.get("personEmail") or ""

        notion_title = f"Kişi Kaydı: {contact_name}"
        notion_content = f"""
Bu kayıt Harran IFTTT otomasyonu üzerinden oluşturuldu.

Otomasyon:
{applet_title}

Kişi Bilgileri:
- Ad Soyad: {contact_name}
- Telefon: {contact_phone or "Belirtilmedi"}
- E-posta: {contact_email or "Belirtilmedi"}

Hedef Notion Alanı:
{target_database or "Varsayılan Notion veritabanı"}

Not:
Bu kayıt, Google Contacts → Notion entegrasyonunun çalıştığını göstermek için oluşturuldu.
"""

        notion_result = create_notion_page(notion_title, notion_content)
        return {"message": "Contacts action işlendi", "notion": notion_result}

    # -----------------------------
    # ANLIK AI GÖREVLERİ
    # -----------------------------

    if event.event_name == "link_ozetle":
        url = event.value
        makale_metni = extract_text_from_url(url)

        if "Hata:" in makale_metni or len(makale_metni) < 50:
            trigger_telegram_action(
                "telegram",
                f"❌ <b>Erişim Engellendi</b>\nBu sayfa bot korumalı.\n🔗 {url}"
            )
            return {"message": "Sayfa okunamadı"}

        prompt = f"""
Aşağıdaki metni dikkatlice oku ve en önemli noktalarını çıkararak profesyonel,
anlaşılır ve akıcı bir Türkçe özet hazırla. Maddeleme kullan:

{makale_metni}
"""

        ai_cevabi = ask_gemini(prompt)

        mesaj = (
            f"<b>📰 BÜLTEN ÖZETİ</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"{ai_cevabi}\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🔗 <b>Kaynak:</b> {url}"
        )

        trigger_telegram_action("telegram", mesaj)

        # Aynı linki arka planda takip listesine ekle.
        # En iyi sonuç için tek makale linki yerine bülten/kategori/ana sayfa linki kullanılmalı.
        watch_result = register_newsletter_watch(url, event.channel or "telegram")

        if watch_result.get("ok"):
            trigger_telegram_action(
                "Bülten Takibi",
                (
                    f"📰 <b>BÜLTEN TAKİBİ AKTİF</b>\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"🔗 <b>Takip edilen link:</b> {safe_html(watch_result.get('url'))}\n"
                    f"📌 <b>Başlangıç link sayısı:</b> {watch_result.get('seen_count', 0)}\n\n"
                    f"✅ <b>Durum:</b> Bu sayfaya yeni makale/haber eklenirse otomatik özetlenecek."
                )
            )

        return {"message": "Bülten başarıyla özetlendi ve arka plan takibi aktifleştirildi", "watch": watch_result}

    if event.event_name == "toplanti_ozetle":
        toplantı_notlari = event.value

        trigger_telegram_action(
            "telegram",
            "⏳ <b>ChatGPT Toplantı Notlarını Düzenliyor...</b>"
        )

        sistem_mesaji = """
Sen kıdemli, ciddi ve profesyonel bir CEO asistanısın.
Gönderilen metni yorum katmadan aşağıdaki şablona uygun çıkar:

**Toplantı Özeti ve Aksiyon Maddeleri**

**Alınan Kararlar:**
* (Karar 1)

**Aksiyon Maddeleri:**
* **[Kişi İsmi]:** [Yapılacak Görev]

**Genel Özet:**
(Toplantının çok kısa özeti)
"""

        prompt = f"Şu notları analiz et:\n\n{toplantı_notlari}"
        chatgpt_cevabi = ask_chatgpt(prompt, sistem_mesaji)

        mesaj = (
            f"<b>📝 TOPLANTI RAPORU</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"{chatgpt_cevabi}\n"
            f"━━━━━━━━━━━━━━━━━━"
        )

        trigger_telegram_action("telegram", mesaj)

        return {"message": "Toplantı notu analiz edildi"}

    if event.event_name == "linkedin_olustur":
        url = event.value
        makale_metni = extract_text_from_url(url)

        if "Hata:" in makale_metni or len(makale_metni) < 50:
            trigger_telegram_action(
                "telegram",
                f"❌ <b>Link okunamadı</b>\nBu sayfa bot korumalı olabilir.\n🔗 {url}"
            )
            return {"message": "Link okunamadı"}

        sistem_mesaji = """
Sen profesyonel bir LinkedIn içerik üreticisisin.
Aşağıdaki metinden Türkçe, akıcı, dikkat çekici ama abartısız bir LinkedIn gönderisi hazırla.

Format:
- Güçlü bir giriş cümlesi
- 3-5 maddelik çıkarım
- Kısa kapanış yorumu
- 3 uygun hashtag
"""

        prompt = f"Şu yazıdan LinkedIn gönderisi oluştur:\n\n{makale_metni}"
        linkedin_metni = ask_chatgpt(prompt, sistem_mesaji)

        mesaj = (
            f"<b>💼 LINKEDIN GÖNDERİ TASLAĞI</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"{linkedin_metni}\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🔗 <b>Kaynak:</b> {url}"
        )

        trigger_telegram_action("telegram", mesaj)

        return {"message": "LinkedIn gönderisi oluşturuldu"}

    # -----------------------------
    # KAYIT VE KURAL ÇALIŞTIRMA
    # -----------------------------

    db_event = Event(
        type=event.event_name,
        value=event.value,
        device_id=event.source
    )

    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    rules = db.query(Rule).all()

    for rule in rules:
        try:
            if rule.action and rule.action.startswith("chatgpt_email"):
                parts = rule.action.split("_")

                channel = parts[2]
                user_email = parts[3]
                app_password = parts[4]
                target_sender = rule.trigger.replace("email_from_", "")

                email_data = check_unread_emails(
                    target_sender,
                    user_email,
                    app_password
                )

                if email_data:
                    prompt = f"""
Aşağıdaki e-postayı Türkçe, kısa ve profesyonel şekilde özetle.

Kurallar:
- Markdown kullanma.
- Yıldız işareti kullanma.
- "Elbette" diye başlama.
- En fazla 5 madde yaz.
- Önemli aksiyon, tarih veya karar varsa belirt.
- Son satırda "Aksiyon Gerekiyor mu?" bilgisini yaz.

Gönderen: {email_data.get('sender', 'Bilinmeyen gönderen')} <{email_data.get('sender_email', '')}>
Konu: {email_data['subject']}

E-posta içeriği:
{email_data['body']}
"""

                    ozet = ask_chatgpt(prompt)
                    formatted_message = format_email_summary_message(email_data, ozet)

                    if channel == "email":
                        send_email_notification(
                            user_email,
                            f"Yeni E-Posta: {email_data['subject']}",
                            clean_ai_text(ozet)
                        )
                    else:
                        trigger_telegram_action(
                            "E-posta Özeti",
                            formatted_message
                        )

                continue

            if event.event_name in rule.trigger or (
                event.value and str(event.value) in rule.trigger
            ):
                if rule.action == "telegram":
                    trigger_telegram_action(
                        "telegram",
                        f"🔔 Kural tetiklendi: {rule.trigger} (Değer: {event.value})"
                    )
                else:
                    trigger_telegram_action(rule.action, str(event.value))

        except Exception as e:
            print(f"⚠️ Kural çalıştırılırken hata: {e}")

    return {
        "message": "Event başarıyla işlendi",
        "saved_event_id": db_event.id
    }


# -----------------------------
# BACKGROUND WORKER
# -----------------------------

def check_external_apis():
    global son_mesaj_zamani
    global son_piyasa_mesaj_zamani
    global son_notion_ozet_zamani

    su_an = datetime.datetime.now().strftime("%H:%M")

    db = SessionLocal()

    try:
        rules = db.query(Rule).all()

        fetched_data = {}

        try:
            fetched_data["bitcoin"] = get_crypto_price("bitcoin")
            fetched_data["btc"] = fetched_data["bitcoin"]

            fetched_data["usd"] = get_crypto_price("usd")
            fetched_data["dolar"] = fetched_data["usd"]

            fetched_data["eur"] = get_crypto_price("eur")
            fetched_data["euro"] = fetched_data["eur"]

            fetched_data["gold"] = get_crypto_price("gold")
            fetched_data["gram"] = fetched_data["gold"]
            fetched_data["gram_altin"] = fetched_data["gold"]
            fetched_data["altin"] = fetched_data["gold"]

            fetched_data["weather"] = 1

        except Exception as e:
            print(f"Veri çekme hatası: {e}")

        try:
            sync_newsletter_watches()
        except Exception as e:
            print(f"⚠️ Bülten takip kontrolü hatası: {e}")

        for rule in rules:
            try:
                if rule.action and rule.action.startswith("chatgpt_email"):
                    parts = rule.action.split("_")

                    channel = parts[2]
                    user_email = parts[3]
                    app_password = parts[4]
                    target_sender = rule.trigger.replace("email_from_", "")

                    print(f"🔍 {target_sender} için mail kutusu taranıyor...")

                    email_data = check_unread_emails(
                        target_sender,
                        user_email,
                        app_password
                    )

                    if email_data:
                        print(f"✅ Mail bulundu: {email_data['subject']}")

                        prompt = f"""
Aşağıdaki e-postayı Türkçe, kısa ve profesyonel şekilde özetle.

Kurallar:
- Markdown kullanma.
- Yıldız işareti kullanma.
- "Elbette" diye başlama.
- En fazla 5 madde yaz.
- Önemli aksiyon, tarih veya karar varsa belirt.
- Son satırda "Aksiyon Gerekiyor mu?" bilgisini yaz.

Gönderen: {email_data.get('sender', 'Bilinmeyen gönderen')} <{email_data.get('sender_email', '')}>
Konu: {email_data['subject']}

E-posta içeriği:
{email_data['body']}
"""

                        ozet = ask_chatgpt(prompt)
                        formatted_message = format_email_summary_message(email_data, ozet)

                        if channel == "email":
                            send_email_notification(
                                user_email,
                                f"Yeni E-Posta: {email_data['subject']}",
                                clean_ai_text(ozet)
                            )
                        else:
                            trigger_telegram_action(
                                "E-posta Özeti",
                                formatted_message
                            )

                elif rule.action and rule.action.startswith("google_contacts_to_notion|"):
                    parts = rule.action.split("|")

                    channel = parts[1] if len(parts) > 1 else "telegram"
                    notify_email = parts[2] if len(parts) > 2 else ""
                    target_database = parts[3] if len(parts) > 3 else ""

                    sync_new_google_contacts_to_notion(
                        channel=channel,
                        notify_email=notify_email,
                        target_database=target_database
                    )

                elif rule.action and rule.action.startswith("gmail_to_notion|"):
                    parts = rule.action.split("|")

                    channel = parts[1]
                    user_email = parts[2]
                    app_password = parts[3]

                    target_sender = rule.trigger.split("|")[0].replace("email_from_", "")

                    email_data = check_unread_emails(
                        target_sender,
                        user_email,
                        app_password
                    )

                    if email_data:
                        prompt = f"""
Aşağıdaki e-postayı profesyonel şekilde özetle.

Konu: {email_data['subject']}
İçerik: {email_data['body']}
"""

                        summary = ask_chatgpt(prompt)

                        notion_result = create_notion_page(
                            f"Mail Özeti: {email_data['subject']}",
                            summary
                        )

                        send_business_notification(
                            channel,
                            user_email,
                            "Gmail Notion Kaydı",
                            (
                                f"📧 <b>Gmail → Notion</b>\n\n"
                                f"{notion_result['message']}\n\n{summary}"
                            )
                        )

                elif rule.action and rule.action.startswith("gmail_to_trello|"):
                    parts = rule.action.split("|")

                    channel = parts[1]
                    user_email = parts[2]
                    app_password = parts[3]

                    trigger_parts = rule.trigger.split("|")
                    target_sender = trigger_parts[0].replace("email_from_", "")
                    keyword = "urgent"

                    if len(trigger_parts) > 1 and trigger_parts[1].startswith("keyword_"):
                        keyword = trigger_parts[1].replace("keyword_", "")

                    email_data = check_unread_emails(
                        target_sender,
                        user_email,
                        app_password
                    )

                    email_text = ""

                    if email_data:
                        email_text = f"{email_data['subject']} {email_data['body']}"

                    if email_data and keyword.lower() in email_text.lower():
                        prompt = f"""
Aşağıdaki önemli e-postayı profesyonel bir Trello görev kartına dönüştür.

Kurallar:
- Markdown kullanma.
- "Elbette" diye başlama.
- Kısa, net ve görev odaklı yaz.
- Önce uygun bir görev başlığı öner.
- Ardından 3-5 maddelik kısa görev açıklaması üret.
- Varsa yapılacak aksiyonları belirt.

Gönderen: {email_data.get('sender', 'Bilinmeyen gönderen')} <{email_data.get('sender_email', '')}>
Konu: {email_data['subject']}

E-posta içeriği:
{email_data['body']}
"""

                        task_desc = ask_chatgpt(prompt)
                        clean_task_desc = clean_ai_text(task_desc)

                        sender_name = email_data.get("sender", "Bilinmeyen gönderen")
                        sender_email = email_data.get("sender_email", "")
                        mail_subject = email_data.get("subject", "Konu yok")

                        trello_card_title = f"Mail Görevi: {mail_subject}"

                        trello_result = create_trello_card(
                            trello_card_title,
                            clean_task_desc
                        )

                        safe_sender = html.escape(sender_name)
                        safe_sender_email = html.escape(sender_email)
                        safe_subject = html.escape(mail_subject)
                        safe_keyword = html.escape(keyword)
                        safe_card_title = html.escape(trello_card_title)

                        short_task_desc = clean_task_desc
                        if len(short_task_desc) > 900:
                            short_task_desc = short_task_desc[:900] + "..."

                        safe_task_desc = html.escape(short_task_desc)
                        trello_url = html.escape(trello_result.get("url", ""))

                        if trello_result.get("ok"):
                            telegram_message = (
                                f"🧩 <b>GMAIL → TRELLO KARTI OLUŞTURULDU</b>\n"
                                f"━━━━━━━━━━━━━━━━━━\n"
                                f"👤 <b>Gönderen:</b> {safe_sender}"
                                f"{f' &lt;{safe_sender_email}&gt;' if safe_sender_email else ''}\n"
                                f"📝 <b>E-posta Konusu:</b> {safe_subject}\n"
                                f"🔎 <b>Yakalanan Anahtar Kelime:</b> {safe_keyword}\n\n"
                                f"📌 <b>Trello Kart Başlığı:</b>\n"
                                f"{safe_card_title}\n\n"
                                f"📋 <b>Görev Açıklaması:</b>\n"
                                f"{safe_task_desc}\n\n"
                                f"🔗 <b>Trello Kartı:</b>\n"
                                f"{trello_url}\n\n"
                                f"✅ <b>Durum:</b> E-posta analiz edildi ve Trello kartına dönüştürüldü."
                            )
                        else:
                            telegram_message = (
                                f"❌ <b>GMAIL → TRELLO HATASI</b>\n"
                                f"━━━━━━━━━━━━━━━━━━\n"
                                f"👤 <b>Gönderen:</b> {safe_sender}"
                                f"{f' &lt;{safe_sender_email}&gt;' if safe_sender_email else ''}\n"
                                f"📝 <b>E-posta Konusu:</b> {safe_subject}\n"
                                f"🔎 <b>Anahtar Kelime:</b> {safe_keyword}\n\n"
                                f"⚠️ <b>Hata:</b>\n"
                                f"{html.escape(trello_result.get('message', 'Trello kartı oluşturulamadı.'))}"
                            )

                        send_business_notification(
                            channel,
                            user_email,
                            "Gmail Trello Kartı",
                            telegram_message
                        )

                elif rule.action and rule.action.startswith("gemini_weather"):
                    parts = rule.action.split("_")

                    selected_city = parts[2] if len(parts) > 2 else "Sivas"
                    selected_time = parts[3] if len(parts) > 3 else "12:00"

                    if su_an == selected_time and su_an != son_mesaj_zamani:
                        son_mesaj_zamani = su_an

                        weather = get_real_weather(selected_city)
                        yorum = ask_gemini(f"{weather} durumu için sarkastik yorum yap.")

                        mesaj = (
                            f"<b>🚀 HARRAN OTOMASYON - RAPOR</b>\n"
                            f"🏙 <b>Şehir:</b> {selected_city}\n"
                            f"🤖 <b>Gemini:</b> {yorum}"
                        )

                        trigger_telegram_action("telegram", mesaj)

                elif rule.action and rule.action.startswith("notion_daily_summary|"):
                    parts = rule.action.split("|")

                    channel = parts[1] if len(parts) > 1 else "telegram"
                    notify_email = parts[2] if len(parts) > 2 else ""

                    summary_time = rule.trigger.replace("notion_daily_summary_", "")

                    if su_an == summary_time and son_notion_ozet_zamani != su_an:
                        son_notion_ozet_zamani = su_an

                        notion_data = read_notion_database_items(limit=10)

                        if not notion_data["ok"]:
                            send_business_notification(
                                channel,
                                notify_email,
                                "Notion Günlük Özet Hatası",
                                (
                                    f"❌ <b>Notion Günlük Özet Hatası</b>\n\n"
                                    f"{notion_data['message']}"
                                )
                            )
                            continue

                        items_text = "\n".join(
                            [f"- {item}" for item in notion_data["items"]]
                        )

                        prompt = f"""
Aşağıdaki Notion kayıtlarını günlük görev özeti gibi düzenle.

Kurallar:
- Markdown kullanma.
- Yıldız işareti kullanma.
- Kalın yazı formatı kullanma.
- --- ayırıcı çizgi kullanma.
- Temiz, sade ve Telegram'da okunabilir yaz.
- Başlıkları emojiyle ayırabilirsin.
- Kısa, motive edici ve uygulanabilir olsun.

Kayıtlar:
{items_text}
"""

                        summary = ask_gemini(prompt)
                        summary = clean_ai_text(summary)
                        summary = summary.replace("---", "")
                        summary = summary.replace("###", "")
                        summary = re.sub(r"\n{3,}", "\n\n", summary).strip()

                        message = f"""
📝 <b>Notion Günlük Görev Özeti</b>

{summary}
"""

                        send_business_notification(
                            channel,
                            notify_email,
                            "Notion Günlük Görev Özeti",
                            message
                        )

                elif rule.action == "gemini_market_summary":
                    su_an_zaman = datetime.datetime.now()

                    if (
                        son_piyasa_mesaj_zamani is None
                        or (su_an_zaman - son_piyasa_mesaj_zamani).total_seconds() >= 1800
                    ):
                        son_piyasa_mesaj_zamani = su_an_zaman

                        btc = fetched_data.get("bitcoin", "Bulunamadı")
                        usd = fetched_data.get("usd", "Bulunamadı")
                        eur = fetched_data.get("eur", "Bulunamadı")
                        gold = fetched_data.get("gold", "Bulunamadı")

                        prompt = (
                            f"Bitcoin {btc} Dolar, Dolar {usd} TL, Euro {eur} TL, "
                            f"Gram altın {gold} TL. Komik ve sarkastik bir özet yaz."
                        )

                        ai_cevabi = ask_gemini(prompt)

                        mesaj = (
                            f"<b>📈 PİYASA ÖZETİ</b>\n"
                            f"💰 <b>BTC:</b> ${btc}\n"
                            f"💵 <b>USD:</b> {usd} ₺\n"
                            f"💶 <b>EUR:</b> {eur} ₺\n"
                            f"🥇 <b>GRAM ALTIN:</b> {gold} ₺\n"
                            f"🤖 <b>Gemini:</b> {ai_cevabi}"
                        )

                        trigger_telegram_action("telegram", mesaj)

                elif rule.trigger:
                    rule_trigger_lower = str(rule.trigger or "").lower()

                    for event_type, value in fetched_data.items():
                        if event_type in rule_trigger_lower:
                            if value in [None, "", "Hata"]:
                                print(f"⚠️ {event_type} verisi alınamadı, kural atlandı.")
                                continue

                            parts = str(rule.trigger).split()

                            if len(parts) == 3:
                                try:
                                    threshold = float(str(parts[2]).replace(",", "").strip())
                                    numeric_value = float(
                                        str(value)
                                        .replace(",", "")
                                        .replace("₺", "")
                                        .replace("$", "")
                                        .strip()
                                    )
                                except Exception as e:
                                    print(f"⚠️ Sayısal dönüşüm hatası ({event_type}={value}): {e}")
                                    continue

                                if (
                                    (">" in parts[1] and numeric_value > threshold)
                                    or ("<" in parts[1] and numeric_value < threshold)
                                    or ("==" in parts[1] and numeric_value >= threshold)
                                ):
                                    trigger_telegram_action(
                                        event_type.upper(),
                                        (
                                            f"🚨 UYARI: {event_type.upper()} "
                                            f"({value}) eşiği geçti!"
                                        )
                                    )

            except Exception as e:
                print(f"⚠️ Kural işlenirken hata: {e}")

    finally:
        db.close()


# -----------------------------
# STARTUP
# -----------------------------

@app.on_event("startup")
def startup():
    print("🚀 Uygulama başlıyor...")

    Base.metadata.create_all(bind=engine)

    try:
        start_mqtt()
        print("✅ MQTT başlatıldı")

    except Exception as e:
        print("⚠️ MQTT başlatılamadı:", e)

    if not scheduler.running:
        scheduler.add_job(process_telegram_commands, "interval", seconds=5)
        scheduler.add_job(check_external_apis, "interval", seconds=60)

        scheduler.start()

        print("✅ Scheduler başlatıldı")
