# app/services/shopping.py

def get_shopping_services():
    return [
        {
            "id": "price_tracker",
            "name": "Fiyat Takibi",
            "category": "Alışveriş",
            "description": "Bir ürünün fiyat değişimini takip etmek için kullanılabilir.",
            "triggers": [
                "price_dropped",
                "price_above_limit"
            ],
            "actions": [
                "send_telegram_notification"
            ]
        },
        {
            "id": "shopping_list",
            "name": "Alışveriş Listesi",
            "category": "Alışveriş",
            "description": "Alışveriş listesi oluşturma veya Notion'a kaydetme işlemleri.",
            "triggers": [
                "new_shopping_item"
            ],
            "actions": [
                "save_to_notion"
            ]
        }
    ]