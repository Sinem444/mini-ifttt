# app/services/developer_tools.py
"""
Geliştirici Araçları servisleri.

Bu dosya şu kartların backend tarafındaki iş mantığını destekler:
1. Dış sistemden webhook event alma
2. Başka bir sisteme webhook request gönderme
3. Yeni GitHub issue açılınca Telegram bildirimi gönderme
4. Yeni GitHub issue açılınca Trello kartı oluşturma
5. GitHub issue veya genel webhook event gelince Trello kartı oluşturma

Not:
- Telegram'a gönderme işlemini genelde api/webhooks.py veya main.py içinde
  core.action.trigger_telegram_action("telegram", build_webhook_message(payload))
  şeklinde çağırabilirsin.
- Trello kartı oluşturmak için .env içinde şu değerler olmalı:
  TRELLO_API_KEY
  TRELLO_API_TOKEN
  TRELLO_LIST_ID
"""

import datetime
import html
import os
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv


load_dotenv(override=True)


# ---------------------------------------------------------------------------
# GENEL YARDIMCI FONKSİYONLAR
# ---------------------------------------------------------------------------

def get_env_value(key: str, default: str = "") -> str:
    return os.getenv(key, default)


def safe(value: Any) -> str:
    """
    Telegram HTML parse_mode için güvenli metin üretir.
    """
    return html.escape(str(value or ""))


def now_text() -> str:
    return datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")


def is_github_issue_opened(payload: Dict[str, Any]) -> bool:
    return (
        isinstance(payload, dict)
        and payload.get("action") == "opened"
        and isinstance(payload.get("issue"), dict)
    )


def is_github_push(payload: Dict[str, Any]) -> bool:
    return (
        isinstance(payload, dict)
        and isinstance(payload.get("repository"), dict)
        and isinstance(payload.get("commits"), list)
    )


def get_github_issue_data(payload: Dict[str, Any]) -> Dict[str, str]:
    """
    GitHub issue webhook payload'undan gerekli alanları çıkarır.
    """
    issue = payload.get("issue", {}) or {}
    repo = payload.get("repository", {}) or {}
    sender = payload.get("sender", {}) or {}

    repo_name = (
        repo.get("full_name")
        or repo.get("name")
        or "Bilinmeyen repo"
    )

    return {
        "repo_name": str(repo_name),
        "issue_title": str(issue.get("title", "Başlıksız issue")),
        "issue_url": str(issue.get("html_url", "")),
        "issue_number": str(issue.get("number", "")),
        "sender": str(sender.get("login", "Bilinmeyen kullanıcı")),
        "issue_body": str(issue.get("body", "") or ""),
    }


# ---------------------------------------------------------------------------
# TELEGRAM MESAJ ÜRETİCİLERİ
# ---------------------------------------------------------------------------

def build_github_issue_message(payload: Dict[str, Any]) -> str:
    """
    GitHub'da yeni issue açıldığında Telegram'a gidecek profesyonel mesaj.
    """
    data = get_github_issue_data(payload)

    return f"""
🚨 <b>GITHUB'DA YENİ ISSUE AÇILDI</b>
━━━━━━━━━━━━━━━━━━━━

📦 <b>Repo:</b> {safe(data["repo_name"])}
👤 <b>Açan:</b> {safe(data["sender"])}
📌 <b>Başlık:</b> {safe(data["issue_title"])}
🔢 <b>Issue No:</b> #{safe(data["issue_number"])}

🔗 <b>Issue Linki:</b>
{safe(data["issue_url"])}

✅ <b>Durum:</b> GitHub issue webhook'u Mini IFTTT tarafından yakalandı ve Telegram bildirimi oluşturuldu.
""".strip()


def build_github_push_message(payload: Dict[str, Any]) -> str:
    repo = payload.get("repository", {}) or {}
    sender = payload.get("sender", {}) or {}
    commits = payload.get("commits", []) or []

    repo_name = repo.get("full_name") or repo.get("name", "Bilinmeyen repo")
    sender_name = sender.get("login", "Bilinmeyen kullanıcı")
    commit_count = len(commits)
    last_commit = commits[-1].get("message", "Commit mesajı yok") if commits else "Commit yok"
    compare_url = payload.get("compare", "")

    return f"""
🚀 <b>GITHUB PUSH BİLDİRİMİ</b>
━━━━━━━━━━━━━━━━━━━━

📦 <b>Repo:</b> {safe(repo_name)}
👤 <b>Gönderen:</b> {safe(sender_name)}
🔢 <b>Commit sayısı:</b> {safe(commit_count)}
📝 <b>Son commit:</b> {safe(last_commit)}

🔗 <b>Karşılaştırma linki:</b>
{safe(compare_url)}

✅ <b>Durum:</b> GitHub push webhook'u Mini IFTTT tarafından yakalandı.
""".strip()


def build_general_webhook_message(payload: Dict[str, Any]) -> str:
    source = payload.get("source", "Dış Sistem")
    message = payload.get("message", "Webhook isteği alındı.")
    status = payload.get("status", "received")

    return f"""
🔗 <b>WEBHOOK EVENT ALINDI</b>
━━━━━━━━━━━━━━━━━━━━

🌐 <b>Kaynak:</b> {safe(source)}
📩 <b>Mesaj:</b> {safe(message)}
📌 <b>Durum:</b> {safe(status)}
🕒 <b>Zaman:</b> {safe(now_text())}

🤖 <b>Mini IFTTT bildirimi:</b>
Dış sistemden gelen webhook isteği başarıyla yakalandı ve Telegram'a iletildi.
""".strip()


def build_webhook_message(payload: Any) -> str:
    """
    GitHub veya genel webhook payload'ından Telegram'a gönderilecek mesajı üretir.
    Bu fonksiyon eski kodla uyumlu kalması için korunmuştur.
    """
    if not isinstance(payload, dict):
        return f"""
🔔 <b>YENİ WEBHOOK TETİKLENDİ</b>
━━━━━━━━━━━━━━━━━━━━

📩 <b>Gelen veri:</b>
{safe(payload)}
""".strip()

    if is_github_issue_opened(payload):
        return build_github_issue_message(payload)

    if is_github_push(payload):
        return build_github_push_message(payload)

    return build_general_webhook_message(payload)


# ---------------------------------------------------------------------------
# DIŞ SİSTEME WEBHOOK REQUEST GÖNDERME
# ---------------------------------------------------------------------------

def build_outgoing_webhook_payload(
    message: str = "Mini IFTTT dış sisteme webhook gönderdi.",
    status: str = "success",
    source: str = "Mini IFTTT Developer Tools",
    extra: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    payload = {
        "source": source,
        "message": message,
        "status": status,
        "sent_at": datetime.datetime.now().isoformat(),
    }

    if isinstance(extra, dict):
        payload.update(extra)

    return payload


def send_webhook_request(
    target_url: str,
    message: str = "Mini IFTTT dış sisteme webhook gönderdi.",
    status: str = "success",
    source: str = "Mini IFTTT Developer Tools",
    extra: Optional[Dict[str, Any]] = None,
    timeout: int = 15
) -> Dict[str, Any]:
    """
    Mini IFTTT -> dış sistem webhook request gönderir.
    Frontend'deki "Başka bir sisteme webhook request gönderme" kartı için kullanılır.
    """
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

    outgoing_payload = build_outgoing_webhook_payload(
        message=message,
        status=status,
        source=source,
        extra=extra,
    )

    try:
        response = requests.post(
            target_url,
            json=outgoing_payload,
            timeout=timeout,
        )

        return {
            "ok": True,
            "message": "Webhook request başarıyla gönderildi.",
            "target_url": target_url,
            "status_code": response.status_code,
            "sent_payload": outgoing_payload,
            "response_preview": response.text[:500],
        }

    except Exception as e:
        return {
            "ok": False,
            "message": "Webhook request gönderilemedi.",
            "error": str(e),
            "target_url": target_url,
            "sent_payload": outgoing_payload,
        }


def build_outgoing_webhook_telegram_message(result: Dict[str, Any]) -> str:
    """
    Dış sisteme webhook gönderme sonucu Telegram'a bildirilecek mesaj.
    """
    if result.get("ok"):
        return f"""
⚡ <b>WEBHOOK REQUEST GÖNDERİLDİ</b>
━━━━━━━━━━━━━━━━━━━━

🌐 <b>Hedef URL:</b>
{safe(result.get("target_url"))}

📩 <b>Gönderilen mesaj:</b>
{safe((result.get("sent_payload") or {}).get("message"))}

📌 <b>HTTP Durumu:</b> {safe(result.get("status_code"))}

🤖 <b>Mini IFTTT bildirimi:</b>
Sistem dış bir webhook adresine JSON formatında POST isteği gönderdi.
""".strip()

    return f"""
❌ <b>WEBHOOK REQUEST GÖNDERİLEMEDİ</b>
━━━━━━━━━━━━━━━━━━━━

🌐 <b>Hedef URL:</b>
{safe(result.get("target_url"))}

⚠️ <b>Hata:</b>
{safe(result.get("message"))}
{safe(result.get("error"))}
""".strip()


# ---------------------------------------------------------------------------
# TRELLO KART OLUŞTURMA
# ---------------------------------------------------------------------------

def create_trello_card(name: str, desc: str = "", due: Optional[str] = None) -> Dict[str, Any]:
    """
    Trello listesine kart oluşturur.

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

    params = {
        "key": trello_api_key,
        "token": trello_api_token,
        "idList": trello_list_id,
        "name": name[:160],
        "desc": desc[:8000],
    }

    if due:
        params["due"] = due

    try:
        response = requests.post(
            "https://api.trello.com/1/cards",
            params=params,
            timeout=15,
        )

        if response.status_code in [200, 201]:
            data = response.json()
            return {
                "ok": True,
                "message": "Trello kartı oluşturuldu.",
                "url": data.get("url", ""),
                "id": data.get("id", ""),
                "name": data.get("name", name),
            }

        return {
            "ok": False,
            "message": f"Trello hatası: {response.status_code} - {response.text}",
        }

    except Exception as e:
        return {
            "ok": False,
            "message": f"Trello bağlantı hatası: {str(e)}",
        }


def create_trello_card_from_github_issue(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    GitHub issue payload'undan Trello kartı oluşturur.
    Kart: "Yeni GitHub issue açılınca Trello kartı oluşturma"
    """
    if not is_github_issue_opened(payload):
        return {
            "ok": False,
            "message": "Bu payload GitHub issue opened payload'u değil."
        }

    data = get_github_issue_data(payload)

    card_title = f"GitHub Issue #{data['issue_number']}: {data['issue_title']}"
    card_desc = f"""
GitHub'da yeni issue açıldı.

Repo: {data['repo_name']}
Açan: {data['sender']}
Başlık: {data['issue_title']}
Issue No: #{data['issue_number']}
Link: {data['issue_url']}

Açıklama:
{data['issue_body'] or "Açıklama yok."}

Bu kart Mini IFTTT tarafından GitHub issue webhook'u ile otomatik oluşturuldu.
""".strip()

    result = create_trello_card(card_title, card_desc)
    result["source"] = "github_issue"
    result["issue_url"] = data["issue_url"]
    result["issue_title"] = data["issue_title"]

    return result


def create_trello_card_from_webhook_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Genel webhook payload'undan Trello kartı oluşturur.
    Kart: "GitHub issue veya Webhook event gelince Trello kartı oluşturma"
    """
    if is_github_issue_opened(payload):
        return create_trello_card_from_github_issue(payload)

    source = payload.get("source", "Dış Sistem")
    message = payload.get("message", "Webhook event alındı.")
    status = payload.get("status", "received")

    card_title = f"Webhook Event: {message}"[:160]
    card_desc = f"""
Dış sistemden webhook event alındı.

Kaynak: {source}
Durum: {status}
Mesaj: {message}
Zaman: {now_text()}

Payload:
{payload}

Bu kart Mini IFTTT tarafından webhook event ile otomatik oluşturuldu.
""".strip()

    result = create_trello_card(card_title, card_desc)
    result["source"] = "generic_webhook"
    return result


def build_trello_result_message(result: Dict[str, Any]) -> str:
    """
    Trello kart oluşturma sonucunu Telegram mesajına çevirir.
    """
    if result.get("ok"):
        return f"""
🧩 <b>TRELLO KARTI OLUŞTURULDU</b>
━━━━━━━━━━━━━━━━━━━━

📌 <b>Kart:</b> {safe(result.get("name"))}
🔗 <b>Kart Linki:</b>
{safe(result.get("url"))}

✅ <b>Durum:</b> GitHub/Webhook event Mini IFTTT tarafından Trello kartına dönüştürüldü.
""".strip()

    return f"""
❌ <b>TRELLO KARTI OLUŞTURULAMADI</b>
━━━━━━━━━━━━━━━━━━━━

⚠️ <b>Hata:</b>
{safe(result.get("message"))}
""".strip()


# ---------------------------------------------------------------------------
# TEK NOKTADAN İŞLEME
# ---------------------------------------------------------------------------

def process_developer_webhook(payload: Dict[str, Any], action: str = "telegram") -> Dict[str, Any]:
    """
    api/webhooks.py içinden kullanılabilecek tek merkez fonksiyon.

    action değerleri:
    - telegram: webhook payload'ını Telegram mesajına çevirir.
    - trello: payload'dan Trello kartı oluşturur.
    - github_issue_to_trello: sadece GitHub issue ise Trello kartı oluşturur.
    """
    if action == "trello":
        trello_result = create_trello_card_from_webhook_payload(payload)
        return {
            "ok": trello_result.get("ok", False),
            "type": "trello",
            "trello": trello_result,
            "telegram_message": build_trello_result_message(trello_result),
        }

    if action == "github_issue_to_trello":
        trello_result = create_trello_card_from_github_issue(payload)
        return {
            "ok": trello_result.get("ok", False),
            "type": "github_issue_to_trello",
            "trello": trello_result,
            "telegram_message": build_trello_result_message(trello_result),
        }

    return {
        "ok": True,
        "type": "telegram",
        "telegram_message": build_webhook_message(payload),
    }


# ---------------------------------------------------------------------------
# FRONTEND SERVİS LİSTESİ
# ---------------------------------------------------------------------------

def get_developer_tools_services():
    return [
        {
            "id": "incoming_webhook",
            "name": "Dış sistemden webhook event alma",
            "category": "Geliştirici araçları",
            "description": "Dış bir sistemden gelen POST webhook isteğini event olarak yakalar ve Telegram bildirimi gönderir.",
            "triggers": [
                "incoming_webhook"
            ],
            "actions": [
                "process_payload",
                "send_telegram_notification"
            ],
            "setup_note": "Payload URL: http://127.0.0.1:8000/webhook/incoming. Gerçek dış sistem testi için ngrok kullanılabilir."
        },
        {
            "id": "outgoing_webhook",
            "name": "Başka bir sisteme webhook request gönderme",
            "category": "Geliştirici araçları",
            "description": "Mini IFTTT, kullanıcı tarafından girilen hedef webhook URL'sine JSON formatında POST isteği gönderir.",
            "triggers": [
                "manual_activation"
            ],
            "actions": [
                "send_webhook_request"
            ],
            "setup_fields": [
                "targetUrl",
                "message",
                "status"
            ]
        },
        {
            "id": "github_issue_telegram",
            "name": "Yeni GitHub issue açılınca Telegram bildirimi gönderme",
            "category": "Geliştirici araçları",
            "description": "GitHub Issues webhook payload'unu yakalar; repo adı, issue başlığı, açan kullanıcı ve link bilgilerini Telegram'a gönderir.",
            "triggers": [
                "github_issue_opened"
            ],
            "actions": [
                "send_telegram_notification"
            ],
            "setup_note": "GitHub repo ayarlarında Webhooks bölümüne /webhook/incoming endpoint'i eklenmelidir."
        },
        {
            "id": "github_issue_trello",
            "name": "Yeni GitHub issue açılınca Trello kartı oluşturma",
            "category": "Geliştirici araçları",
            "description": "GitHub'da yeni issue açıldığında issue başlığı ve linkiyle Trello kartı oluşturur.",
            "triggers": [
                "github_issue_opened"
            ],
            "actions": [
                "create_trello_card"
            ],
            "required_env": [
                "TRELLO_API_KEY",
                "TRELLO_API_TOKEN",
                "TRELLO_LIST_ID"
            ]
        },
        {
            "id": "webhook_to_trello",
            "name": "GitHub issue veya Webhook event gelince Trello kartı oluşturma",
            "category": "Geliştirici araçları",
            "description": "GitHub issue veya genel webhook event geldiğinde bu olayı Trello kartına dönüştürür.",
            "triggers": [
                "github_issue_opened",
                "incoming_webhook"
            ],
            "actions": [
                "create_trello_card"
            ],
            "required_env": [
                "TRELLO_API_KEY",
                "TRELLO_API_TOKEN",
                "TRELLO_LIST_ID"
            ]
        }
    ]
