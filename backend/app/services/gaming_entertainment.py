# app/services/gaming_entertainment.py

def get_gaming_entertainment_services():
    return [
        {
            "id": "game_reminder",
            "name": "Oyun Hatırlatıcısı",
            "category": "Oyun ve eğlence",
            "description": "Oyun etkinliği veya yayın zamanı için hatırlatma oluşturur.",
            "triggers": [
                "game_event_time",
                "stream_started"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        },
        {
            "id": "entertainment_note",
            "name": "Eğlence Notları",
            "category": "Oyun ve eğlence",
            "description": "Film, oyun veya etkinlik önerilerini kaydetmek için kullanılabilir.",
            "triggers": [
                "new_entertainment_note"
            ],
            "actions": [
                "save_to_notion"
            ]
        }
    ]