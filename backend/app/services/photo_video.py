# app/services/photo_video.py

def get_photo_video_services():
    return [
        {
            "id": "image_note",
            "name": "Fotoğraf Notu",
            "category": "Fotoğraf ve video",
            "description": "Fotoğraf veya video ile ilgili notların kaydedilmesini sağlar.",
            "triggers": [
                "new_photo_note",
                "new_video_note"
            ],
            "actions": [
                "save_to_notion"
            ]
        },
        {
            "id": "media_summary",
            "name": "Medya Özeti",
            "category": "Fotoğraf ve video",
            "description": "Medya içerikleri için açıklama veya özet üretmeye uygun yapı sağlar.",
            "triggers": [
                "media_description_requested"
            ],
            "actions": [
                "summarize_with_ai"
            ]
        }
    ]