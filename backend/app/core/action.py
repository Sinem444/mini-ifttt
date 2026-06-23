import os
import re
import html
import requests
from pathlib import Path


def load_env():
    possible_paths = [
        Path.cwd() / ".env",
        Path(__file__).resolve().parent / ".env",
        Path(__file__).resolve().parent.parent / ".env",
        Path(__file__).resolve().parent.parent.parent / ".env",
    ]

    for env_path in possible_paths:
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                line = line.strip()

                if not line or line.startswith("#") or "=" not in line:
                    continue

                key, value = line.split("=", 1)
                os.environ.setdefault(
                    key.strip(),
                    value.strip().strip('"').strip("'")
                )


load_env()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID") or os.getenv("CHAT_ID")


def pretty_rule_name(rule_name, current_value=""):
    text = str(rule_name or "").strip()

    # Eğer çağıran yer yanlışlıkla action gönderiyorsa:
    # Mesela rule_name = "telegram" geliyorsa, mesaj içinden USD/EUR/BITCOIN yakala.
    if text.lower() in ["", "telegram", "gemini summary", "gemini_summary"]:
        match = re.search(r"UYARI:\s*([A-Za-zÇĞİÖŞÜçğıöşü0-9 _/-]+?)\s*\(", str(current_value))
        if match:
            text = match.group(1).strip()

    text = text.replace("custom_", "")
    text = text.replace("_", " ")

    operators = ["==", ">=", "<=", ">", "<"]
    for op in operators:
        if op in text:
            text = text.split(op)[0].strip()
            break

    labels = {
        "usd": "USD",
        "eur": "EUR",
        "bitcoin": "Bitcoin",
        "gold": "Altın",
        "stock": "Borsa",
        "market": "Piyasa",
        "temperature": "Sıcaklık",
        "humidity": "Nem",
        "wind speed": "Rüzgar Hızı",
        "rain probability": "Yağmur Olasılığı",
        "light level": "Işık Seviyesi",
        "energy": "Enerji",
        "motion": "Hareket",
        "followers": "Takipçi",
        "weather": "Hava Durumu",
    }

    lower_text = text.lower()

    if lower_text in labels:
        return labels[lower_text]

    return text.title() if text else "Bilinmeyen Kural"


def trigger_telegram_action(rule_name, current_value):
    if not TOKEN or not CHAT_ID:
        print("❌ [Telegram] TELEGRAM_BOT_TOKEN veya TELEGRAM_CHAT_ID bulunamadı.")
        return

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    current_value = str(current_value or "")

    # Eğer mesaj zaten özel hazırlanmışsa direkt gönder.
    if (
        "<b>" in current_value
        or "⏳" in current_value
        or "BÜLTEN" in current_value
        or "PİYASA" in current_value
    ):
        text = current_value
    else:
        clean_rule = html.escape(pretty_rule_name(rule_name, current_value))
        clean_value = html.escape(current_value)

        text = (
            f"🚨 <b>HARRAN OTOMASYON UYARISI</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"📌 <b>Kural:</b> {clean_rule}\n"
            f"📊 <b>Değer:</b> {clean_value}\n"
            f"✅ <b>Durum:</b> Tetiklendi!"
        )

    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }

    try:
        response = requests.post(url, json=payload, timeout=10)

        if response.status_code == 200:
            print("✅ [Telegram] Bildirim gönderildi.")
        else:
            print("❌ [Telegram] API hata verdi:", response.status_code, response.text)

    except Exception as e:
        print(f"❌ [Telegram] Hata: {e}")