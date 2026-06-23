# app/services/registry.py

from services.ai import get_ai_services
from services.business_tools import get_business_tools_services
from services.people import get_people_services
from services.developer_tools import get_developer_tools_services

from services.finance_payments import get_finance_payments_services
from services.gaming_entertainment import get_gaming_entertainment_services
from services.health_fitness import get_health_fitness_services
from services.journaling_personal_data import get_journaling_personal_data_services
from services.location import get_location_services
from services.mobile_devices import get_mobile_devices_services
from services.music import get_music_services
from services.news_information import get_news_information_services
from services.notifications import get_notifications_services
from services.photo_video import get_photo_video_services
from services.podcasts import get_podcasts_services
from services.project_management import get_project_management_services
from services.shopping import get_shopping_services
from services.social_media import get_social_media_services
from services.website_blog import get_website_blog_services
from services.youtube_channels import get_youtube_channels_services


def get_all_services():
    return {
        "Yapay zeka": get_ai_services(),
        "İş araçları": get_business_tools_services(),
        "Kişiler": get_people_services(),
        "Geliştirici araçları": get_developer_tools_services(),

        "Finans ve ödemeler": get_finance_payments_services(),
        "Oyun ve eğlence": get_gaming_entertainment_services(),
        "Sağlık ve fitness": get_health_fitness_services(),
        "Günlük tutma ve kişisel veriler": get_journaling_personal_data_services(),
        "Konum": get_location_services(),
        "Mobil cihazlar ve aksesuarlar": get_mobile_devices_services(),
        "Müzik": get_music_services(),
        "Haberler ve bilgiler": get_news_information_services(),
        "Bildirimler": get_notifications_services(),
        "Fotoğraf ve video": get_photo_video_services(),
        "Podcasts": get_podcasts_services(),
        "Proje yönetimi ve yapılacaklar": get_project_management_services(),
        "Alışveriş": get_shopping_services(),
        "Sosyal medya": get_social_media_services(),
        "Web sitesi ve blog": get_website_blog_services(),
        "YouTube Kanalları": get_youtube_channels_services(),
    }


def get_services_as_list():
    all_services = get_all_services()
    result = []

    for category_name, services in all_services.items():
        result.append(
            {
                "category": category_name,
                "services": services
            }
        )

    return result