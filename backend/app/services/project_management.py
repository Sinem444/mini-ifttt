# app/services/project_management.py

def get_project_management_services():
    return [
        {
            "id": "trello",
            "name": "Trello",
            "category": "Proje yönetimi ve yapılacaklar",
            "description": "Trello kart oluşturma, atama ve tamamlanan görevleri takip etme işlemleri.",
            "triggers": [
                "new_card",
                "card_assigned",
                "card_completed"
            ],
            "actions": [
                "create_trello_card",
                "send_telegram_notification",
                "save_to_notion"
            ]
        },
        {
            "id": "notion_tasks",
            "name": "Notion Görevleri",
            "category": "Proje yönetimi ve yapılacaklar",
            "description": "Notion görevlerini oluşturma ve günlük özetleme işlemleri.",
            "triggers": [
                "new_task",
                "daily_summary_time"
            ],
            "actions": [
                "create_notion_page",
                "summarize_with_ai"
            ]
        }
    ]