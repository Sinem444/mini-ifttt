# app/services/social_media.py

def get_social_media_services():
    return [
        {
            "id": "linkedin_post",
            "name": "LinkedIn Gönderisi",
            "category": "Sosyal medya",
            "description": "Bir linkten veya metinden LinkedIn gönderisi oluşturur.",
            "triggers": [
                "article_link_submitted"
            ],
            "actions": [
                "linkedin_olustur",
                "send_telegram_notification"
            ]
        },
        {
            "id": "social_caption",
            "name": "Sosyal Medya Açıklaması",
            "category": "Sosyal medya",
            "description": "Sosyal medya paylaşımı için açıklama metni üretir.",
            "triggers": [
                "caption_requested"
            ],
            "actions": [
                "generate_caption_with_ai"
            ]
        }
    ]