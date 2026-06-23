# app/services/health_fitness.py

def get_health_fitness_services():
    return [
        {
            "id": "water_reminder",
            "name": "Su İçme Hatırlatıcısı",
            "category": "Sağlık ve fitness",
            "description": "Belirli aralıklarla su içme hatırlatması gönderir.",
            "triggers": [
                "scheduled_time"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        },
        {
            "id": "workout_reminder",
            "name": "Egzersiz Hatırlatıcısı",
            "category": "Sağlık ve fitness",
            "description": "Egzersiz zamanlarını hatırlatır.",
            "triggers": [
                "workout_time"
            ],
            "actions": [
                "send_telegram_notification",
                "save_to_notion"
            ]
        }
    ]