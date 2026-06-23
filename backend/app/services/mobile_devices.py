# app/services/mobile_devices.py

def get_mobile_devices_services():
    return [
        {
            "id": "device_notification",
            "name": "Mobil Cihaz Bildirimi",
            "category": "Mobil cihazlar ve aksesuarlar",
            "description": "Mobil cihazlar için genel bildirim aksiyonları sağlar.",
            "triggers": [
                "device_event"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        },
        {
            "id": "battery_reminder",
            "name": "Batarya Hatırlatıcısı",
            "category": "Mobil cihazlar ve aksesuarlar",
            "description": "Cihaz bataryası veya şarj durumu için hatırlatma üretir.",
            "triggers": [
                "battery_low"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        }
    ]