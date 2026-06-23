# app/services/location.py

def get_location_services():
    return [
        {
            "id": "weather_by_location",
            "name": "Konuma Göre Hava Durumu",
            "category": "Konum",
            "description": "Belirli bir şehir veya konuma göre hava durumu bildirimi gönderir.",
            "triggers": [
                "scheduled_weather_check"
            ],
            "actions": [
                "send_weather_report",
                "send_telegram_notification"
            ]
        },
        {
            "id": "location_reminder",
            "name": "Konum Hatırlatıcısı",
            "category": "Konum",
            "description": "Belirli bir konumla ilgili not veya hatırlatma oluşturur.",
            "triggers": [
                "location_selected"
            ],
            "actions": [
                "save_to_notion",
                "send_telegram_notification"
            ]
        }
    ]