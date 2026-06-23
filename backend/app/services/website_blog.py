# app/services/website_blog.py

def get_website_blog_services():
    return [
        {
            "id": "blog_summary",
            "name": "Blog Yazısı Özeti",
            "category": "Web sitesi ve blog",
            "description": "Blog yazılarını veya web sayfalarını özetler.",
            "triggers": [
                "blog_link_submitted"
            ],
            "actions": [
                "link_ozetle",
                "summarize_with_ai"
            ]
        },
        {
            "id": "blog_to_linkedin",
            "name": "Blogdan LinkedIn İçeriği",
            "category": "Web sitesi ve blog",
            "description": "Blog yazısından LinkedIn gönderisi üretir.",
            "triggers": [
                "blog_link_submitted"
            ],
            "actions": [
                "linkedin_olustur"
            ]
        }
    ]