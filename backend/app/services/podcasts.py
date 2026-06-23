# app/services/podcasts.py

def get_podcasts_services():
    return [
        {
            "id": "podcast_summary",
            "name": "Podcast Özeti",
            "category": "Podcasts",
            "description": "Podcast notlarını veya transkriptlerini özetlemek için kullanılır.",
            "triggers": [
                "podcast_text_added"
            ],
            "actions": [
                "summarize_with_ai",
                "save_to_notion"
            ]
        },
        {
            "id": "podcast_reminder",
            "name": "Podcast Hatırlatıcısı",
            "category": "Podcasts",
            "description": "Yeni podcast bölümü veya dinleme hatırlatması oluşturur.",
            "triggers": [
                "new_episode",
                "scheduled_time"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        }
    ]