from fastapi import APIRouter, Request
import datetime
import html
import requests

from core.action import trigger_telegram_action

try:
    from services.developer_tools import (
        is_github_issue_opened,
        get_github_issue_data,
        build_github_issue_message,
        create_trello_card_from_github_issue,
    )
except Exception as import_error:
    is_github_issue_opened = None
    get_github_issue_data = None
    build_github_issue_message = None
    create_trello_card_from_github_issue = None

router = APIRouter()


def safe(value):
    return html.escape(str(value or ""))


def now_text():
    return datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")


def is_github_issue_payload(payload):
    if callable(is_github_issue_opened):
        return is_github_issue_opened(payload)

    return (
        isinstance(payload, dict)
        and payload.get("action") == "opened"
        and isinstance(payload.get("issue"), dict)
    )


def github_issue_data(payload):
    if callable(get_github_issue_data):
        return get_github_issue_data(payload)

    issue = payload.get("issue", {}) or {}
    repo = payload.get("repository", {}) or {}
    sender = payload.get("sender", {}) or {}
    return {
        "repo_name": repo.get("full_name") or repo.get("name") or "Bilinmeyen repo",
        "sender": sender.get("login", "Bilinmeyen kullanıcı"),
        "issue_title": issue.get("title", "Başlıksız issue"),
        "issue_number": issue.get("number", ""),
        "issue_url": issue.get("html_url", ""),
        "issue_body": issue.get("body", "") or "",
    }


def github_issue_telegram_message(payload):
    if callable(build_github_issue_message):
        return build_github_issue_message(payload)

    data = github_issue_data(payload)
    return f"""
🚨 <b>GITHUB'DA YENİ ISSUE AÇILDI</b>
━━━━━━━━━━━━━━━━━━━━

📦 <b>Repo:</b> {safe(data.get("repo_name"))}
👤 <b>Açan:</b> {safe(data.get("sender"))}
📌 <b>Başlık:</b> {safe(data.get("issue_title"))}
🔢 <b>Issue No:</b> #{safe(data.get("issue_number"))}

🔗 <b>Issue Linki:</b>
{safe(data.get("issue_url"))}
""".strip()


@router.get("/webhook/incoming")
def webhook_info():
    return {
        "ok": True,
        "message": "Webhook endpoint aktif. POST isteği gönderebilirsiniz.",
        "example": {
            "source": "Bitirme Demo",
            "message": "Webhook testi başarıyla çalıştı",
            "status": "success"
        }
    }


@router.post("/webhook/github/issues/telegram")
async def github_issue_to_telegram(request: Request):
    payload = await request.json()
    if not is_github_issue_payload(payload):
        return {
            "ok": False,
            "message": "Bu endpoint yalnızca yeni açılan GitHub issue eventlerini kabul eder."
        }

    trigger_telegram_action("telegram", github_issue_telegram_message(payload))
    return {
        "ok": True,
        "type": "github_issue_to_telegram",
        "message": "GitHub issue alındı ve Telegram bildirimi gönderildi.",
    }


@router.post("/webhook/github/issues/trello")
async def github_issue_to_trello(request: Request):
    payload = await request.json()
    if not is_github_issue_payload(payload):
        return {
            "ok": False,
            "message": "Bu endpoint yalnızca yeni açılan GitHub issue eventlerini kabul eder."
        }

    if not callable(create_trello_card_from_github_issue):
        return {
            "ok": False,
            "message": "Trello servisi yüklenemedi."
        }

    trello_result = create_trello_card_from_github_issue(payload)
    return {
        "ok": trello_result.get("ok", False),
        "type": "github_issue_to_trello",
        "message": trello_result.get("message", "Trello işlemi tamamlandı."),
        "trello": trello_result,
    }


@router.post("/webhook/incoming")
async def incoming_webhook(request: Request):
    try:
        try:
            payload = await request.json()
        except Exception:
            raw_body = await request.body()
            payload = {"raw": raw_body.decode("utf-8", errors="ignore")}

        # Geriye dönük genel endpoint, GitHub issue için yalnızca Telegram gönderir.
        if is_github_issue_payload(payload):
            trigger_telegram_action("telegram", github_issue_telegram_message(payload))
            print("✅ GitHub issue webhook yakalandı:", payload)

            return {
                "ok": True,
                "type": "github_issue_to_telegram",
                "message": "GitHub issue webhook'u alındı ve Telegram bildirimi gönderildi.",
                "received": payload,
            }

        # Genel webhook mesajı
        source = payload.get("source", "Dış Sistem") if isinstance(payload, dict) else "Dış Sistem"
        message = payload.get("message", "Webhook isteği alındı.") if isinstance(payload, dict) else "Webhook isteği alındı."
        status = payload.get("status", "received") if isinstance(payload, dict) else "received"

        telegram_message = f"""
🔗 <b>WEBHOOK EVENT ALINDI</b>
━━━━━━━━━━━━━━━━━━━━

🌐 <b>Kaynak:</b> {safe(source)}
📩 <b>Mesaj:</b> {safe(message)}
📌 <b>Durum:</b> {safe(status)}
🕒 <b>Zaman:</b> {safe(now_text())}

🤖 <b>Mini IFTTT bildirimi:</b>
Dış sistemden gelen webhook isteği başarıyla yakalandı ve Telegram'a iletildi.
""".strip()

        trigger_telegram_action("telegram", telegram_message)
        print("✅ Webhook yakalandı:", payload)

        return {
            "ok": True,
            "message": "Webhook başarıyla alındı ve Telegram bildirimi gönderildi.",
            "received": payload
        }

    except Exception as e:
        print("❌ Webhook endpoint hatası:", e)

        # Hata olsa bile terminalde görünür ve response döner
        return {
            "ok": False,
            "message": "Webhook alınırken hata oluştu.",
            "error": str(e)
        }


@router.post("/webhook/{webhook_id}")
async def dynamic_webhook(webhook_id: str, request: Request):
    try:
        try:
            payload = await request.json()
        except Exception:
            raw_body = await request.body()
            payload = {"raw": raw_body.decode("utf-8", errors="ignore")}

        source = payload.get("source", f"Webhook ID: {webhook_id}") if isinstance(payload, dict) else f"Webhook ID: {webhook_id}"
        message = payload.get("message", "Dinamik webhook isteği alındı.") if isinstance(payload, dict) else "Dinamik webhook isteği alındı."
        status = payload.get("status", "received") if isinstance(payload, dict) else "received"

        telegram_message = f"""
🔗 <b>DİNAMİK WEBHOOK EVENT ALINDI</b>
━━━━━━━━━━━━━━━━━━━━

🆔 <b>Webhook ID:</b> {safe(webhook_id)}
🌐 <b>Kaynak:</b> {safe(source)}
📩 <b>Mesaj:</b> {safe(message)}
📌 <b>Durum:</b> {safe(status)}
🕒 <b>Zaman:</b> {safe(now_text())}

🤖 <b>Mini IFTTT bildirimi:</b>
Dış sistemden gelen webhook isteği başarıyla işlendi.
""".strip()

        trigger_telegram_action("telegram", telegram_message)
        print("✅ Dinamik webhook yakalandı:", webhook_id, payload)

        return {
            "ok": True,
            "webhook_id": webhook_id,
            "message": "Dinamik webhook başarıyla alındı.",
            "received": payload
        }

    except Exception as e:
        print("❌ Dinamik webhook endpoint hatası:", e)

        return {
            "ok": False,
            "message": "Dinamik webhook alınırken hata oluştu.",
            "error": str(e)
        }


@router.post("/developer/send-webhook")
async def send_webhook_request(request: Request):
    try:
        data = await request.json()

        target_url = data.get("targetUrl") or data.get("target_url")
        message = data.get("message") or "Mini IFTTT webhook request gönderdi."
        status = data.get("status") or "success"
        source = data.get("source") or "Mini IFTTT Developer Tools"

        if not target_url:
            return {
                "ok": False,
                "message": "Hedef webhook URL boş olamaz."
            }

        if not str(target_url).startswith(("http://", "https://")):
            return {
                "ok": False,
                "message": "Webhook URL http:// veya https:// ile başlamalı."
            }

        outgoing_payload = {
            "source": source,
            "message": message,
            "status": status,
            "sent_at": datetime.datetime.now().isoformat()
        }

        response = requests.post(
            target_url,
            json=outgoing_payload,
            timeout=15
        )

        telegram_message = f"""
⚡ <b>WEBHOOK REQUEST GÖNDERİLDİ</b>
━━━━━━━━━━━━━━━━━━━━

🌐 <b>Hedef URL:</b>
{safe(target_url)}

📩 <b>Gönderilen mesaj:</b>
{safe(message)}

📌 <b>HTTP Durumu:</b> {response.status_code}

🤖 <b>Mini IFTTT bildirimi:</b>
Sistem dış bir webhook adresine JSON formatında POST isteği gönderdi.
""".strip()

        trigger_telegram_action("telegram", telegram_message)
        print("✅ Dış sisteme webhook gönderildi:", target_url, outgoing_payload)

        return {
            "ok": True,
            "message": "Webhook request başarıyla gönderildi.",
            "target_url": target_url,
            "status_code": response.status_code,
            "sent_payload": outgoing_payload,
            "response_preview": response.text[:500]
        }

    except Exception as e:
        print("❌ Webhook request gönderme hatası:", e)

        return {
            "ok": False,
            "message": "Webhook request gönderilemedi.",
            "error": str(e)
        }
