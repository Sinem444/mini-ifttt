# app/services/news_information.py

def get_news_information_services():
    return [
        {
            "id": "link_summary",
            "name": "Link Özetleme",
            "category": "Haberler ve bilgiler",
            "description": "Bir haber veya web linkini okuyup AI ile özetler.",
            "triggers": [
                "link_submitted"
            ],
            "actions": [
                "link_ozetle",
                "send_telegram_notification"
            ]
        },
        {
            "id": "daily_news_summary",
            "name": "Günlük Haber Özeti",
            "category": "Haberler ve bilgiler",
            "description": "Günlük haber veya bilgi akışını özetlemek için kullanılabilir.",
            "triggers": [
                "scheduled_time"
            ],
            "actions": [
                "summarize_with_ai",
                "send_telegram_notification"
            ]
        }
    ]