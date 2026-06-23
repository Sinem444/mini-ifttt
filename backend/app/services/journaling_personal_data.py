# app/services/journaling_personal_data.py

def get_journaling_personal_data_services():
    return [
        {
            "id": "daily_journal",
            "name": "Günlük Notu",
            "category": "Günlük tutma ve kişisel veriler",
            "description": "Günlük notlarını kaydetmek ve özetlemek için kullanılır.",
            "triggers": [
                "new_journal_entry"
            ],
            "actions": [
                "save_to_notion",
                "summarize_with_ai"
            ]
        },
        {
            "id": "mood_tracker",
            "name": "Ruh Hali Takibi",
            "category": "Günlük tutma ve kişisel veriler",
            "description": "Kullanıcının günlük ruh hali bilgisini kaydedebilir.",
            "triggers": [
                "new_mood_entry"
            ],
            "actions": [
                "save_to_notion"
            ]
        }
    ]