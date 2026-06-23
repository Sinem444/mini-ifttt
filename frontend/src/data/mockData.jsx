import { MessageCircle } from 'lucide-react';
import React from 'react';
import { 
  Globe, Instagram, Music, CheckSquare, Zap, Phone, MessageSquare, 
  Briefcase, CloudSun, HeartPulse, Twitter, Database, Activity, 
  PenTool, Layout, Plus, Cloud, Mail, BookOpen, Github, Youtube, 
  DollarSign, Cpu, Table, Calendar, Bell, Users, Video, 
  Gamepad2, Code, Terminal, Smartphone, MapPin, ShoppingCart, 
  Mic, Rss, Tv, CheckCircle, Book, ImageIcon, CreditCard, Link,
  Wallet, Map, StickyNote, Radio, CloudLightning, AlertTriangle,
  HardDrive, Headphones, ShoppingBag, Layers
} from 'lucide-react';

export const triggerOptions = [
  { value: "temperature", label: "Sıcaklık 🌡️" },
  { value: "humidity", label: "Nem 💧" },
  { value: "wind_speed", label: "Rüzgar Hızı 💨" },
  { value: "rain_probability", label: "Yağmur Olasılığı 🌧️" },
  { value: "usd", label: "Dolar Kuru 💵" },
  { value: "eur", label: "Euro Kuru 💶" },
  { value: "gold", label: "Gram Altın 🏅" },
  { value: "bitcoin", label: "Bitcoin ₿" },
  { value: "light_level", label: "Işık Seviyesi ☀️" },
  { value: "energy", label: "Enerji Tüketimi ⚡" },
  { value: "followers", label: "Takipçi Sayısı 👥" },
  { value: "stock", label: "Stok Durumu 📦" },
  { value: "motion", label: "Hareket Sensörü 🚶" },
];  

export const appletsData = [
  { title: "Android duvar kağıdınızı NASA'nın Günün Görüntüsü yap ", color: "#2d2e5f", icon: <Globe />, users: "364k", cat: "Haberler ve bilgiler" },
  { title: "Instagram fotoğraflarını X'te (Twitter) paylaş", color: "#e4405f", icon: <Instagram />, users: "604k", cat: "Sosyal medya" },
  { title: "Spotify Discover Weekly şarkılarını arşive kaydet", color: "#1db954", icon: <Music />, users: "124k", cat: "Müzik" },
  { title: "Google Takvim'de hızlı etkinlik oluştur", color: "#4285f4", icon: <CheckSquare />, users: "132k", cat: "İş araçları" },
  { title: "Borsa yükseldiğinde IFTTT bildirimi al", color: "#222", icon: <Zap />, users: "2.5k", cat: "Finans ve ödemeler" },
  { title: "Cevapsız çağrılardan sonra zil sesini aç", color: "#8bc34a", icon: <Phone />, users: "88k", cat: "Akıllı ev ve IoT" },
  
  // --- YAPAY ZEKA ---
  { title: "Gelen uzun e-postaları ChatGPT ile özetle", color: "#10a37f", icon: <MessageSquare />, users: "245k", cat: "Yapay zeka", service: "ChatGPT (OpenAI)" },
  { title: "Blog yazılarından ChatGPT ile otomatik LinkedIn gönderisi oluştur.Yeni blog yazısı bulununca Telegram’a LinkedIn taslağı gönderir.", color: "#10a37f", icon: <Briefcase />, users: "180k", cat: "Yapay zeka", service: "ChatGPT (OpenAI)" },
  { title: "Toplantı notlarını ChatGPT ile analiz edip aksiyon maddeleri çıkar", color: "#10a37f", icon: <CheckSquare />, users: "95k", cat: "Yapay zeka", service: "ChatGPT (OpenAI)" },
  
  { title: "Hava durumunu Gemini'a eğlenceli yorumlat", color: "#4285f4", icon: <CloudSun />, users: "128k", cat: "Yapay zeka", service: "Google Gemini" },
  { title: "İngilizce bültenleri Gemini ile Türkçe özetleyip Telegram'a at", color: "#4285f4", icon: <Globe />, users: "210k", cat: "Yapay zeka", service: "Google Gemini" },
  { title: "Kripto/Borsa düştüğünde Gemini'dan beni teselli eden bir mesaj iste", color: "#4285f4", icon: <HeartPulse />, users: "55k", cat: "Yapay zeka", service: "Google Gemini" },
  
  { title: "X (Twitter) mesajlarını Hugging Face ile analiz et, öfkeliyse sessize al", color: "#ffd21e", icon: <Twitter />, users: "62k", cat: "Yapay zeka", service: "Hugging Face (AI)" },
  { title: "Müşteri yorumlarını Hugging Face ile (Olumlu/Olumsuz) etiketleyip Notion'a kaydet", color: "#ffd21e", icon: <Database />, users: "44k", cat: "Yapay zeka", service: "Hugging Face (AI)" },
  { title: "Haberlerde Hugging Face ile duygu analizi yap, sadece pozitifleri gönder", color: "#ffd21e", icon: <Activity />, users: "89k", cat: "Yapay zeka", service: "Hugging Face (AI)" },
  
  { title: "Blog yazısı için AI Image Gen ile kapak resmi üret", color: "#e83e8c", icon: <PenTool />, users: "85k", cat: "Yapay zeka", service: "AI Image Gen" },
  { title: "Günün hava durumuna uygun AI Image Gen ile sanatsal duvar kağıdı oluştur", color: "#e83e8c", icon: <Layout />, users: "112k", cat: "Yapay zeka", service: "AI Image Gen" },
  { title: "Beğendiğin şarkı sözlerinden AI Image Gen ile sürrealist tablo çiz", color: "#e83e8c", icon: <Music />, users: "30k", cat: "Yapay zeka", service: "AI Image Gen" },
  
  // --- İŞ ARAÇLARI ---
  { title: "Google Calendar'da yeni etkinlik oluştur", color: "#4285f4", icon: <CheckSquare />, users: "85k", cat: "İş araçları", service: "Google Calendar" },
  { title: "Bugünkü takvimi AI ile özetleyip Telegram'a gönder", color: "#4285f4", icon: <Bell />, users: "64k", cat: "İş araçları", service: "Google Calendar" },
  { title: "Toplantıdan 15 dakika önce Telegram hatırlatması gönder", color: "#4285f4", icon: <CloudSun />, users: "42k", cat: "İş araçları", service: "Google Calendar" },
  { title: "Yeni e-postaları AI ile özetleyip Telegram'a gönder", color: "#ea4335", icon: <Mail />, users: "245k", cat: "İş araçları", service: "Gmail" },
  { title: "Belirli göndericiden gelen e-postaları Notion'a kaydet", color: "#ea4335", icon: <Database />, users: "73k", cat: "İş araçları", service: "Gmail" },
  { title: "Önemli e-postaları Trello kartına dönüştür", color: "#ea4335", icon: <Layout />, users: "91k", cat: "İş araçları", service: "Gmail" },
  { title: "AI çıktısını Notion sayfasına kaydet", color: "#000000", icon: <BookOpen />, users: "112k", cat: "İş araçları", service: "Notion" },
  { title: "Yeni görevleri Notion veritabanına ekle", color: "#000000", icon: <Database />, users: "98k", cat: "İş araçları", service: "Notion" },
  { title: "Notion görevlerini günlük Telegram özeti olarak gönder", color: "#000000", icon: <Bell />, users: "57k", cat: "İş araçları", service: "Notion" },
  { title: "Yeni Trello kartı oluştur", color: "#0079bf", icon: <Layout />, users: "120k", cat: "İş araçları", service: "Trello" },
  { title: "Trello kartı tamamlanınca Notion'a kaydet", color: "#0079bf", icon: <CheckSquare />, users: "76k", cat: "İş araçları", service: "Trello" },
  { title: "Yeni Trello kartı atanırsa Telegram bildirimi gönder", color: "#0079bf", icon: <Bell />, users: "68k", cat: "İş araçları", service: "Trello" },

  // --- 2. KİŞİLER ---
  { title: "Telegram'dan Rehbere Kayıt", color: "#185abc", icon: <Users />, users: "95k", cat: "Kişiler", service: "Google Contacts" },
  { title: "Yeni kişiyi Notion’a kaydetme", color: "#185abc", icon: <Database />, users: "42k", cat: "Kişiler", service: "Google Contacts" },

  // --- 3. GELİŞTİRİCİ ARAÇLARI ---
  { title: "Dış sistemden webhook event alma", color: "#555555", icon: <Link />, users: "210k", cat: "Geliştirici araçları", service: "Webhooks" },
  { title: "Başka bir sisteme webhook request gönderme", color: "#555555", icon: <Zap />, users: "180k", cat: "Geliştirici araçları", service: "Webhooks" },
  { title: "Yeni GitHub issue açılınca Telegram bildirimi gönderme", color: "#24292e", icon: <Github />, users: "320k", cat: "Geliştirici araçları", service: "GitHub" },
  { title: "Yeni GitHub issue açılınca Trello kartı oluşturma", color: "#24292e", icon: <Layout />, users: "150k", cat: "Geliştirici araçları", service: "GitHub" },

  // --- 4. FİNANS VE ÖDEMELER ---
  { title: "Yeni ödeme alındığında Telegram bildirimi gönderme", color: "#6772e5", icon: <CreditCard />, users: "88k", cat: "Finans ve ödemeler", service: "Stripe" },
  { title: "Stripe ödeme linki oluşturup Gmail ile müşteriye gönderme", color: "#6772e5", icon: <Mail />, users: "45k", cat: "Finans ve ödemeler", service: "Stripe" },
  { title: "Yeni Square siparişi oluşunca Telegram bildirimi gönderme", color: "#eaaa00", icon: <Wallet />, users: "60k", cat: "Finans ve ödemeler", service: "Square" },
  { title: "Yeni Square müşterisini Google Contacts’a ekleme", color: "#eaaa00", icon: <Users />, users: "30k", cat: "Finans ve ödemeler", service: "Square" },

  // --- 5. OYUN VE EĞLENCE ---
  { title: "Twitch yayını başlayınca Telegram bildirimi gönderme", color: "#9146ff", icon: <Tv />, users: "250k", cat: "Oyun ve eğlence", service: "Twitch" },
  { title: "Twitch yayını başlayınca Google Calendar etkinliği oluşturma", color: "#9146ff", icon: <Calendar />, users: "80k", cat: "Oyun ve eğlence", service: "Twitch" },
  { title: "Şu an çalan şarkıyı Telegram’a gönderme", color: "#1db954", icon: <Music />, users: "410k", cat: "Oyun ve eğlence", service: "Spotify" },
  { title: "Şarkıyı Spotify playlist’ine ekleme", color: "#1db954", icon: <Plus />, users: "890k", cat: "Oyun ve eğlence", service: "Spotify" },

  // --- 6. SAĞLIK VE FITNESS ---
  { title: "Yeni aktivite tamamlanınca Telegram bildirimi gönderme", color: "#fc4c02", icon: <Activity />, users: "145k", cat: "Sağlık ve fitness", service: "Strava" },
  { title: "Yeni aktivite tamamlanınca Google Calendar’a egzersiz kaydı oluşturma", color: "#fc4c02", icon: <Calendar />, users: "95k", cat: "Sağlık ve fitness", service: "Strava" },
  { title: "Günlük adım hedefi tamamlanınca Telegram bildirimi gönderme", color: "#00b0b9", icon: <HeartPulse />, users: "220k", cat: "Sağlık ve fitness", service: "Fitbit" },
  { title: "Günlük uyku/aktivite özetini Gmail ile gönderme", color: "#00b0b9", icon: <Mail />, users: "110k", cat: "Sağlık ve fitness", service: "Fitbit" },

  // --- 7. GÜNLÜK TUTMA VE KİŞİSEL VERİLER ---
  { title: "Günlük AI özeti oluşturup Day One’a kaydetme", color: "#54a0ff", icon: <Book />, users: "65k", cat: "Günlük tutma ve kişisel veriler", service: "Day One" },
  { title: "Spotify’da çalan şarkıyı Day One müzik günlüğüne ekleme", color: "#54a0ff", icon: <Music />, users: "40k", cat: "Günlük tutma ve kişisel veriler", service: "Day One" },
  { title: "Günlük alışkanlık / ruh hali kaydını Google Sheets’e ekleme", color: "#0f9d58", icon: <Table />, users: "340k", cat: "Günlük tutma ve kişisel veriler", service: "Google Sheets" },
  { title: "Haftalık kişisel veri özetini Gmail ile gönderme", color: "#0f9d58", icon: <Mail />, users: "180k", cat: "Günlük tutma ve kişisel veriler", service: "Google Sheets" },

  // --- 8. KONUM ---
  { title: "Belirli konuma girince Telegram hatırlatması gönderme", color: "#ea4335", icon: <MapPin />, users: "450k", cat: "Konum", service: "Location" },
  { title: "Belirli konumdan çıkınca Google Sheets’e konum kaydı ekleme", color: "#ea4335", icon: <Map />, users: "120k", cat: "Konum", service: "Location" },
  { title: "Grup üyesi belirlenen alana girince Telegram bildirimi gönderme", color: "#4285f4", icon: <Users />, users: "85k", cat: "Konum", service: "Group Location" },
  { title: "İlk grup üyesi belirlenen alana girince Google Calendar çalışma oturumu oluşturma", color: "#4285f4", icon: <Calendar />, users: "45k", cat: "Konum", service: "Group Location" },

  // --- 9. MOBİL CİHAZLAR VE AKSESUARLAR ---
  { title: "Wi-Fi ağına bağlanınca Telegram bildirimi gönderme", color: "#3ddc84", icon: <Smartphone />, users: "210k", cat: "Mobil cihazlar ve aksesuarlar", service: "Android Device" },
  { title: "Yeni Android bildirimi gelince Google Sheets’e log ekleme", color: "#3ddc84", icon: <Database />, users: "95k", cat: "Mobil cihazlar ve aksesuarlar", service: "Android Device" },
  { title: "Hızlı notu Google Sheets’e kaydetme", color: "#fbbc04", icon: <StickyNote />, users: "320k", cat: "Mobil cihazlar ve aksesuarlar", service: "Note Widget" },
  { title: "Hızlı notu AI ile göreve dönüştürüp Google Calendar’a ekleme", color: "#fbbc04", icon: <Cpu />, users: "150k", cat: "Mobil cihazlar ve aksesuarlar", service: "Note Widget" },

  // --- 10. MÜZİK ---
  { title: "Haftalık müzik özetini Google Sheets’e kaydetme", color: "#d51007", icon: <Radio />, users: "88k", cat: "Müzik", service: "Last.fm" },
  { title: "En çok dinlenen şarkı/sanatçıdan AI destekli Day One müzik günlüğü oluşturma", color: "#d51007", icon: <Book />, users: "45k", cat: "Müzik", service: "Last.fm" },
  { title: "Yeni beğenilen SoundCloud parçasını Telegram’a gönderme", color: "#ff5500", icon: <CloudLightning />, users: "110k", cat: "Müzik", service: "SoundCloud" },
  { title: "Yeni beğenilen SoundCloud parçasını Google Sheets müzik arşivine ekleme", color: "#ff5500", icon: <Database />, users: "65k", cat: "Müzik", service: "SoundCloud" },

  // --- 11. HABERLER VE BİLGİLER ---
  { title: "Yeni RSS haberini AI ile özetleyip Telegram’a gönderme", color: "#f26522", icon: <Rss />, users: "210k", cat: "Haberler ve bilgiler", service: "RSS Feed" },
  { title: "Anahtar kelime geçen RSS haberini Google Sheets’e kaydetme", color: "#f26522", icon: <Table />, users: "145k", cat: "Haberler ve bilgiler", service: "RSS Feed" },
  { title: "Her sabah hava durumu özetini Telegram’a gönderme", color: "#00b0ff", icon: <CloudSun />, users: "850k", cat: "Haberler ve bilgiler", service: "Weather Underground" },
  { title: "Yağmur bekleniyorsa Google Calendar’a hatırlatma ekleme", color: "#00b0ff", icon: <Calendar />, users: "420k", cat: "Haberler ve bilgiler", service: "Weather Underground" },

  // --- 12. BİLDİRİMLER ---
  { title: "Telegram mesajı gönderme", color: "#0088cc", icon: <MessageSquare />, users: "1.2m", cat: "Bildirimler", service: "Telegram" },
  { title: "Günlük özeti Telegram’a gönderme", color: "#0088cc", icon: <Bell />, users: "450k", cat: "Bildirimler", service: "Telegram" },
  { title: "Kritik otomasyon olayında rich mobile notification gönderme", color: "#000000", icon: <Smartphone />, users: "320k", cat: "Bildirimler", service: "IFTTT Notifications" },
  { title: "Webhook event gelince mobil bildirim gönderme", color: "#000000", icon: <Zap />, users: "180k", cat: "Bildirimler", service: "IFTTT Notifications" },
  { title: "Sistem hatası oluşunca Pushover acil bildirimi gönderme", color: "#21a5eb", icon: <AlertTriangle />, users: "95k", cat: "Bildirimler", service: "Pushover" },
  { title: "Ödeme veya güvenlik olayı için yüksek öncelikli Pushover bildirimi gönderme", color: "#21a5eb", icon: <CreditCard />, users: "65k", cat: "Bildirimler", service: "Pushover" },

  // --- 13. FOTOĞRAF VE VİDEO ---
  { title: "Yeni video yayınlanınca Telegram bildirimi gönderme", color: "#ff0000", icon: <Tv />, users: "340k", cat: "Fotoğraf ve video", service: "YouTube" },
  { title: "Yeni video yayınlanınca Google Sheets içerik arşivine kaydetme", color: "#ff0000", icon: <Database />, users: "150k", cat: "Fotoğraf ve video", service: "YouTube" },
  { title: "Drive klasörüne yeni fotoğraf gelince Telegram bildirimi gönderme", color: "#34a853", icon: <ImageIcon />, users: "280k", cat: "Fotoğraf ve video", service: "Google Drive" },
  { title: "Drive klasörüne yeni medya dosyası gelince Google Sheets medya kataloğuna ekleme", color: "#34a853", icon: <HardDrive />, users: "110k", cat: "Fotoğraf ve video", service: "Google Drive" },

  // --- 14. PODCAST ---
  { title: "Yeni podcast bölümü çıkınca Telegram bildirimi gönderme", color: "#1db954", icon: <Bell />, users: "180k", cat: "Podcasts", service: "Spotify Podcasts" },
  { title: "Kaydedilen podcast bölümünü Google Sheets öğrenme arşivine ekleme", color: "#1db954", icon: <Table />, users: "75k", cat: "Podcasts", service: "Spotify Podcasts" },
  { title: "Yeni podcast bölümünü AI ile özetleyip Gmail ile gönderme", color: "#f44336", icon: <Cpu />, users: "55k", cat: "Podcasts", service: "Podcast RSS Feed" },
  { title: "Anahtar kelime eşleşen podcast bölümünü Google Calendar dinleme planına ekleme", color: "#f44336", icon: <Calendar />, users: "40k", cat: "Podcasts", service: "Podcast RSS Feed" },

  // --- 15. PROJE YÖNETİMİ VE YAPILACAKLAR ---
  { title: "Yeni Trello kartı oluşturulunca Telegram bildirimi gönderme", color: "#0079bf", icon: <Bell />, users: "210k", cat: "Proje yönetimi ve yapılacaklar", service: "Trello" },
  { title: "GitHub issue veya Webhook event gelince Trello kartı oluşturma", color: "#0079bf", icon: <Layout />, users: "140k", cat: "Proje yönetimi ve yapılacaklar", service: "Trello" },
  { title: "Her sabah AI destekli günlük planı Todoist görevi olarak oluşturma", color: "#e44332", icon: <CheckCircle />, users: "320k", cat: "Proje yönetimi ve yapılacaklar", service: "Todoist" },
  { title: "Tamamlanan Todoist görevini Google Sheets üretkenlik kaydına ekleme", color: "#e44332", icon: <Database />, users: "190k", cat: "Proje yönetimi ve yapılacaklar", service: "Todoist" },

  // --- 16. ALIŞVERİŞ ---
  { title: "Yeni eBay siparişi oluşunca Telegram bildirimi gönderme", color: "#e53238", icon: <ShoppingBag />, users: "65k", cat: "Alışveriş", service: "eBay" },
  { title: "Yeni eBay siparişini Google Sheets alışveriş geçmişine kaydetme", color: "#e53238", icon: <Table />, users: "45k", cat: "Alışveriş", service: "eBay" },
  { title: "Hızlı alışveriş notunu Google Sheets alışveriş listesine ekleme", color: "#0f9d58", icon: <ShoppingCart />, users: "410k", cat: "Alışveriş", service: "Shopping List" },
  { title: "Alışveriş listesi hatırlatmasını Telegram’a gönderme", color: "#0f9d58", icon: <Bell />, users: "280k", cat: "Alışveriş", service: "Shopping List" },

  // --- 17. SOSYAL MEDYA ---
  { title: "AI ile sosyal medya postu üretip Buffer kuyruğuna ekleme", color: "#233240", icon: <Layers />, users: "115k", cat: "Sosyal medya", service: "Buffer" },
  { title: "Google Sheets içerik takvimindeki yeni satırı Buffer postuna dönüştürme", color: "#233240", icon: <Table />, users: "85k", cat: "Sosyal medya", service: "Buffer" },
  { title: "Subreddit’te anahtar kelime geçen yeni postu Telegram’a gönderme", color: "#ff4500", icon: <MessageSquare />, users: "320k", cat: "Sosyal medya", service: "Reddit" },
  { title: "Kaydedilen Reddit postunu Google Sheets araştırma arşivine ekleme", color: "#ff4500", icon: <Database />, users: "150k", cat: "Sosyal medya", service: "Reddit" },

  // --- 18. WEB SİTESİ VE BLOG ---
  { title: "AI ile blog taslağı oluşturup WordPress’e kaydetme", color: "#21759b", icon: <PenTool />, users: "140k", cat: "Web sitesi ve blog", service: "WordPress" },
  { title: "Yeni WordPress yazısı yayınlanınca Telegram bildirimi gönderme", color: "#21759b", icon: <Bell />, users: "95k", cat: "Web sitesi ve blog", service: "WordPress" },
  { title: "Webflow form gönderimini Google Sheets lead kaydına dönüştürme", color: "#4353ff", icon: <Database />, users: "65k", cat: "Web sitesi ve blog", service: "Webflow" },
  { title: "Webflow site/CMS güncellemesi sonrası Pushover bildirimi gönderme", color: "#4353ff", icon: <AlertTriangle />, users: "30k", cat: "Web sitesi ve blog", service: "Webflow" },

  // --- 19. YOUTUBE KANALLARI ---
  { title: "Takip edilen kanalda yeni video / Short / livestream çıkınca mobil bildirim gönderme", color: "#ff0000", icon: <Smartphone />, users: "420k", cat: "YouTube Kanalları", service: "YouTube Channel Monitor" },
  { title: "Yeni kanal videosunu Google Sheets kanal takip arşivine ekleme", color: "#ff0000", icon: <Table />, users: "110k", cat: "YouTube Kanalları", service: "YouTube Channel Monitor" },
  { title: "Anahtar kelimeyle eşleşen yeni YouTube videosunu AI ile özetleyip Gmail’e gönderme", color: "#ff0000", icon: <Cpu />, users: "85k", cat: "YouTube Kanalları", service: "YouTube Learning Tracker" },
  { title: "Yeni playlist oluşunca Google Calendar’a öğrenme planı ekleme", color: "#ff0000", icon: <Calendar />, users: "55k", cat: "YouTube Kanalları", service: "YouTube Learning Tracker" },

  // --- SIFIRDAN OLUŞTUR BUTONU ---
  { title: "Sıfırdan kendi Applet'inizi oluşturun", color: "#f3f3f3", icon: <Plus color="#000" />, users: "Başla", cat: "Tüm Servisler" }
];

export const servicesData = [
  // 1. İş Araçları
  { name: "Notion", icon: <BookOpen color="#000" />, cat: "İş araçları" },
  { name: "Gmail", icon: <Mail color="#ea4335" />, cat: "İş araçları" },
  { name: "Google Calendar", icon: <Calendar color="#4285f4" />, cat: "İş araçları" },
  { name: "Trello", icon: <Layout color="#0079bf" />, cat: "İş araçları" },

  // ---> 🌟 YAPAY ZEKA SERVİSLERİ (EKSİKSİZ) <---
  { name: "ChatGPT (OpenAI)", icon: <MessageSquare color="#10a37f" />, cat: "Yapay zeka" },
  { name: "Google Gemini", icon: <Cpu color="#4285f4" />, cat: "Yapay zeka" },
  { name: "Hugging Face (AI)", icon: <Activity color="#ffd21e" />, cat: "Yapay zeka" },
  { name: "AI Image Gen", icon: <PenTool color="#e83e8c" />, cat: "Yapay zeka" },
  // 2. Kişiler
  { name: "Google Contacts", icon: <Users color="#185abc" />, cat: "Kişiler" },

  // 3. Geliştirici Araçları
  { name: "Webhooks", icon: <Link color="#555555" />, cat: "Geliştirici araçları" },
  { name: "GitHub", icon: <Github color="#000" />, cat: "Geliştirici araçları" },

  // 4. Finans ve Ödemeler
  { name: "Stripe", icon: <CreditCard color="#6772e5" />, cat: "Finans ve ödemeler" },
  { name: "Square", icon: <Wallet color="#eaaa00" />, cat: "Finans ve ödemeler" },

  // 5. Oyun ve Eğlence
  { name: "Twitch", icon: <Tv color="#9146ff" />, cat: "Oyun ve eğlence" },
  { name: "Spotify", icon: <Music color="#1db954" />, cat: "Oyun ve eğlence" },

  // 6. Sağlık ve Fitness
  { name: "Strava", icon: <Activity color="#fc4c02" />, cat: "Sağlık ve fitness" },
  { name: "Fitbit", icon: <HeartPulse color="#00b0b9" />, cat: "Sağlık ve fitness" },

  // 7. Günlük Tutma ve Kişisel Veriler
  { name: "Day One", icon: <Book color="#54a0ff" />, cat: "Günlük tutma ve kişisel veriler" },

  // 8. Konum
  { name: "Location", icon: <MapPin color="#ea4335" />, cat: "Konum" },
  { name: "Group Location", icon: <Map color="#4285f4" />, cat: "Konum" },

  // 9. Mobil Cihazlar ve Aksesuarlar
  { name: "Android Device", icon: <Smartphone color="#3ddc84" />, cat: "Mobil cihazlar ve aksesuarlar" },
  { name: "Note Widget", icon: <StickyNote color="#fbbc04" />, cat: "Mobil cihazlar ve aksesuarlar" },

  // 10. Müzik
  { name: "Last.fm", icon: <Radio color="#d51007" />, cat: "Müzik" },
  { name: "SoundCloud", icon: <CloudLightning color="#ff5500" />, cat: "Müzik" },

  // 11. Haberler ve Bilgiler
  { name: "RSS Feed", icon: <Rss color="#f26522" />, cat: "Haberler ve bilgiler" },
  { name: "Weather Underground", icon: <CloudSun color="#00b0ff" />, cat: "Haberler ve bilgiler" },

  // 12. Bildirimler
  { name: "Telegram", icon: <MessageSquare color="#0088cc" />, cat: "Bildirimler" },
  { name: "IFTTT Notifications", icon: <Bell color="#000" />, cat: "Bildirimler" },
  { name: "Pushover", icon: <AlertTriangle color="#21a5eb" />, cat: "Bildirimler" },

  // 13. Fotoğraf ve Video
  { name: "YouTube", icon: <Youtube color="#ff0000" />, cat: "Fotoğraf ve video" },
  { name: "Google Drive", icon: <HardDrive color="#34a853" />, cat: "Fotoğraf ve video" },

  // 14. Podcasts
  { name: "Spotify Podcasts", icon: <Headphones color="#1db954" />, cat: "Podcasts" },
  { name: "Podcast RSS Feed", icon: <Rss color="#f44336" />, cat: "Podcasts" },

  // 15. Proje Yönetimi ve Yapılacaklar
  { name: "Trello", icon: <Layout color="#0079bf" />, cat: "Proje yönetimi ve yapılacaklar" },
  { name: "Todoist", icon: <CheckCircle color="#e44332" />, cat: "Proje yönetimi ve yapılacaklar" },

  // 16. Alışveriş
  { name: "eBay", icon: <ShoppingBag color="#e53238" />, cat: "Alışveriş" },
  { name: "Shopping List", icon: <ShoppingCart color="#0f9d58" />, cat: "Alışveriş" },

  // 17. Sosyal Medya
  { name: "Buffer", icon: <Layers color="#233240" />, cat: "Sosyal medya" },
  { name: "Reddit", icon: <MessageCircle color="#ff4500" />, cat: "Sosyal medya" },

  // 18. Web Sitesi ve Blog
  { name: "WordPress", icon: <PenTool color="#21759b" />, cat: "Web sitesi ve blog" },
  { name: "Webflow", icon: <Layout color="#4353ff" />, cat: "Web sitesi ve blog" },

  // 19. YouTube Kanalları
  { name: "YouTube Channel Monitor", icon: <Tv color="#ff0000" />, cat: "YouTube Kanalları" },
  { name: "YouTube Learning Tracker", icon: <BookOpen color="#ff0000" />, cat: "YouTube Kanalları" }
];

export const categories = [
  "Tüm Servisler", "Yapay zeka", "İş araçları", "Kişiler", "Geliştirici araçları", 
  "Finans ve ödemeler", "Oyun ve eğlence", "Sağlık ve fitness", "Günlük tutma ve kişisel veriler", 
  "Konum", "Mobil cihazlar ve aksesuarlar", "Müzik", "Haberler ve bilgiler", "Bildirimler", 
  "Fotoğraf ve video", "Podcasts", "Proje yönetimi ve yapılacaklar", "Alışveriş", 
  "Sosyal medya", "Web sitesi ve blog", "YouTube Kanalları"
];
