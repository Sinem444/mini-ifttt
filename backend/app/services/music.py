# app/services/music.py

def get_music_services():
    return [
        {
            "id": "spotify",
            "name": "Spotify",
            "category": "Müzik",
            "description": "Spotify çalma listesi ve müzik otomasyonları için kullanılabilir.",
            "triggers": [
                "new_song_played",
                "playlist_updated"
            ],
            "actions": [
                "add_song_to_playlist",
                "send_music_notification"
            ]
        },
        {
            "id": "music_recommendation",
            "name": "Müzik Önerisi",
            "category": "Müzik",
            "description": "AI destekli müzik önerisi oluşturur.",
            "triggers": [
                "mood_selected"
            ],
            "actions": [
                "generate_music_recommendation"
            ]
        }
    ]