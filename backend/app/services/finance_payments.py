# app/services/finance_payments.py

def get_finance_payments_services():
    return [
        {
            "id": "crypto_price",
            "name": "Kripto Fiyat Takibi",
            "category": "Finans ve ödemeler",
            "description": "Bitcoin, dolar ve euro gibi finansal değerleri takip eder.",
            "triggers": [
                "price_above",
                "price_below"
            ],
            "actions": [
                "send_market_summary",
                "send_telegram_notification"
            ]
        },
        {
            "id": "currency_tracker",
            "name": "Döviz Takibi",
            "category": "Finans ve ödemeler",
            "description": "Döviz kurlarını kontrol ederek bildirim gönderebilir.",
            "triggers": [
                "usd_changed",
                "eur_changed"
            ],
            "actions": [
                "send_currency_alert"
            ]
        }
    ]