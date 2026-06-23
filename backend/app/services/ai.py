# app/services/ai.py

import os
import requests
from dotenv import load_dotenv

import google.generativeai as genai


load_dotenv(override=True)


def ask_gemini(prompt_text):
    """
    Gemini ile içerik üretir.
    API key yoksa veya hata olursa projeyi durdurmaz.
    """
    try:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            return "⚠️ Gemini API anahtarı .env içinde tanımlı değil."

        genai.configure(api_key=api_key)

        model = genai.GenerativeModel(model_name="gemini-2.5-flash")
        response = model.generate_content(prompt_text)

        if hasattr(response, "text") and response.text:
            return response.text

        return "⚠️ Gemini boş yanıt döndürdü."

    except Exception as e:
        print(f"❌ Gemini API Hatası: {str(e)}")

        return """
⚠️ Gemini şu anda yanıt veremedi.

Olası sebepler:
- API kotası bitmiş olabilir.
- API key geçersiz olabilir.
- Model erişimi kapalı olabilir.
- Geçici bağlantı sorunu olabilir.

Demo için basit cevap:
İşlem alındı ancak AI çıktısı üretilemedi.
"""


def ask_chatgpt(prompt, system_message="Sen profesyonel ve yardımcı bir asistanın."):
    """
    Projede ChatGPT görevi gibi kullanılan AI fonksiyonu.
    Şu an Gemini üzerinden cevap üretir.
    """
    try:
        gemini_prompt = f"{system_message}\n\nİşte metin:\n{prompt}"
        return ask_gemini(gemini_prompt)

    except Exception as e:
        print(f"❌ ChatGPT/Gemini yönlendirme hatası: {str(e)}")
        return f"⚠️ Hata: {str(e)}"


def extract_text_from_url(url):
    """
    Web sayfasındaki metni okur.
    r.jina.ai üzerinden sayfayı sade metne çevirmeye çalışır.
    """
    try:
        if not url:
            return "Hata: URL boş."

        response = requests.get(f"https://r.jina.ai/{url}", timeout=20)
        text = response.text

        return text[:6000]

    except Exception as e:
        return f"Hata: {e}"


def get_ai_services():
    return [
        {
            "id": "gemini",
            "name": "Gemini",
            "category": "Yapay zeka",
            "description": "Metin özetleme, toplantı notu düzenleme ve içerik üretme işlemleri.",
            "triggers": [
                "link_submitted",
                "meeting_notes_submitted",
                "article_link_submitted"
            ],
            "actions": [
                "link_ozetle",
                "toplanti_ozetle",
                "linkedin_olustur",
                "summarize_with_ai"
            ]
        },
        {
            "id": "chatgpt_proxy",
            "name": "ChatGPT Görevi",
            "category": "Yapay zeka",
            "description": "ChatGPT benzeri görevleri Gemini üzerinden çalıştırır.",
            "triggers": [
                "text_submitted"
            ],
            "actions": [
                "ask_chatgpt",
                "generate_text",
                "summarize_text"
            ]
        }
    ]