# app/services/youtube_channels.py

def get_youtube_channels_services():
    return [
        {
            "id": "youtube_video_summary",
            "name": "YouTube Video Özeti",
            "category": "YouTube Kanalları",
            "description": "YouTube video açıklaması veya transkriptinden özet üretmek için kullanılabilir.",
            "triggers": [
                "new_video",
                "video_text_submitted"
            ],
            "actions": [
                "summarize_with_ai",
                "send_telegram_notification"
            ]
        },
        {
            "id": "youtube_channel_tracker",
            "name": "YouTube Kanal Takibi",
            "category": "YouTube Kanalları",
            "description": "Bir kanala yeni video geldiğinde bildirim göndermeye uygun yapı sağlar.",
            "triggers": [
                "new_channel_video"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        }
    ]