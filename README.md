# Mini IFTTT

Mini IFTTT, farkli servislerde olusan olaylari kosullara baglayip otomatik aksiyonlara donusturen, IFTTT yaklasimini temel alan bir bitirme projesidir. React arayuzu uzerinden otomasyon kurallari olusturulur; FastAPI backend bu kurallari PostgreSQL'de saklar, olaylari isler ve ChatGPT etiketli AI akislari, Gemini, Notion, Gmail, Trello, Google Calendar, Google Contacts, Webhook, GitHub, Telegram ve MQTT entegrasyonlarini calistirir.

> Proje yerel gelistirme ve akademik demo amaciyla hazirlanmistir. Uretim ortamina acmadan once [Guvenlik](#guvenlik) bolumundeki ek onlemleri uygulayin.

## Icindekiler

- [Ozellikler](#ozellikler)
- [Mimari](#mimari)
- [Teknolojiler](#teknolojiler)
- [Proje yapisi](#proje-yapisi)
- [Hizli baslangic](#hizli-baslangic)
- [Manuel kurulum](#manuel-kurulum)
- [Ortam degiskenleri](#ortam-degiskenleri)
- [Entegrasyon kurulumu](#entegrasyon-kurulumu)
- [API ozeti](#api-ozeti)
- [Ornek demo akislari](#ornek-demo-akislari)
- [Test ve kalite kontrolleri](#test-ve-kalite-kontrolleri)
- [Sorun giderme](#sorun-giderme)
- [Guvenlik](#guvenlik)

## Ozellikler

### Calisan temel akislar

- Tetikleyici ve aksiyon metinleriyle otomasyon kurali olusturma, listeleme, guncelleme ve silme
- `/events` uzerinden olay alma ve kayitli kurallari calistirma
- Telegram bot bildirimleri ve Telegram komutlarini periyodik kontrol etme
- Yapay zeka tarafinda ChatGPT etiketli ozet/icerik akislarini ve Google Gemini akislarini calistirma
- Is araclari tarafinda Notion, Gmail, Trello ve Google Calendar applet'lerini calistirma
- Kisiler tarafinda Google Contacts'a kisi ekleme ve yeni kisileri Notion'a aktarma
- Gelistirici araclari tarafinda genel webhook ve GitHub issue webhook akislarini calistirma
- MQTT broker baglantisi
- Hava durumu, doviz, altin ve kripto verilerini kontrol etme
- Bulten/haber sayfalarini periyodik izleme

### Calisan servis mimarisi

| Kategori | Calisan servisler | Ornek calisan uygulamalar |
| --- | --- | --- |
| Yapay zeka | ChatGPT, Google Gemini | E-posta ozetleme, link ozetleme, toplanti notu analizi, hava durumu ve piyasa yorumu |
| Is araclari | Notion, Gmail, Trello, Google Calendar | Notion kaydi, Gmail kontrolu/gonderimi, Trello karti, Calendar etkinligi ve gunluk takvim ozeti |
| Kisiler | Google Contacts | Telegram'dan rehbere kisi ekleme, yeni kisiyi Notion'a aktarma |
| Gelistirici araclari | Webhook, GitHub | Gelen webhook alma, dis sisteme webhook gonderme, GitHub issue'u Telegram/Trello aksiyonuna donusturme |

### Servis katalogu

Arayuz; finans, saglik, muzik, konum, sosyal medya, alisveris ve benzeri 19 kategoride cok sayida applet fikri gosterir. Bu kartlarin bir bolumu genisletilebilir katalog/demo tanimidir; her servis karti aktif bir ucuncu taraf API entegrasyonu anlamina gelmez.

## Mimari

```mermaid
flowchart LR
    UI["React + Vite arayuzu"] -->|REST / JSON| API["FastAPI backend"]
    API --> DB[(PostgreSQL)]
    API --> SCH["APScheduler"]
    API --> MQTT["Mosquitto MQTT"]
    API --> AI["Yapay zeka<br/>ChatGPT akislari / Gemini"]
    API --> WORK["Is araclari\nNotion / Gmail / Trello / Calendar"]
    API --> PEOPLE["Kisiler\nGoogle Contacts"]
    API --> DEV["Gelistirici araclari\nWebhook / GitHub"]
    API --> MSG["Bildirim\nTelegram"]
    DEV -->|GitHub issue ve genel event| API
    EXT["Dis sistemler"] -->|Webhook| DEV
```

Bir otomasyon iki ana parcadan olusur:

1. **Trigger:** Sisteme gelen olay veya kontrol edilen kosul.
2. **Action:** Kosul saglandiginda calisan bildirim ya da entegrasyon islemi.

Backend baslarken veritabani tablolarini olusturur, MQTT istemcisini baslatmayi dener ve zamanlanmis kontrolleri APScheduler ile calistirir. MQTT veya istege bagli bir entegrasyon kullanilamiyorsa uygulama temel API'yi calistirmaya devam eder.

## Teknolojiler

| Katman | Teknoloji |
| --- | --- |
| Arayuz | React 19, Vite 7, Lucide React |
| Backend | Python 3.11, FastAPI, Uvicorn |
| Veri | PostgreSQL 16, SQLAlchemy 2 |
| Zamanlama | APScheduler |
| Mesajlasma | Telegram Bot API, MQTT |
| Is araclari | Notion API, Gmail SMTP/IMAP, Trello API, Google Calendar API |
| Google | Calendar API, People API (Google Contacts), OAuth 2.0 |
| Yapay zeka | ChatGPT etiketli AI akislari, Google Gemini |
| Altyapi | Docker, Docker Compose, Mosquitto |

## Proje Yapisi

```text
mini-ifttt/
├── backend/
│   ├── app/
│   │   ├── api/              # Kural ve webhook route'lari
│   │   ├── core/             # Ayarlar, MQTT ve aksiyon yardimcilari
│   │   ├── services/         # Entegrasyon ve servis kataloglari
│   │   │   ├── ai.py
│   │   │   ├── business_tools.py
│   │   │   ├── developer_tools.py
│   │   │   ├── finance_payments.py
│   │   │   ├── gaming_entertainment.py
│   │   │   ├── health_fitness.py
│   │   │   ├── journaling_personal_data.py
│   │   │   ├── location.py
│   │   │   ├── mobile_devices.py
│   │   │   ├── music.py
│   │   │   ├── news_information.py
│   │   │   ├── notifications.py
│   │   │   ├── people.py
│   │   │   ├── photo_video.py
│   │   │   ├── podcasts.py
│   │   │   ├── project_management.py
│   │   │   ├── registry.py
│   │   │   ├── shopping.py
│   │   │   ├── social_media.py
│   │   │   ├── website_blog.py
│   │   │   └── youtube_channels.py
│   │   ├── main.py           # FastAPI uygulamasi ve olay motoru
│   │   ├── models.py         # SQLAlchemy modelleri
│   │   └── database.py       # Veritabani baglantisi
│   ├── mosquitto/config/     # MQTT broker ayari
│   ├── .env.example          # Backend yapilandirma sablonu
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/components/       # Arayuz bilesenleri
│   ├── src/data/             # Applet ve servis katalogu
│   └── package.json
├── docker-compose.yml
├── SECURITY.md
└── README.md
```

## Hizli Baslangic

### Gereksinimler

- Docker Desktop veya Docker Engine + Compose
- Node.js 20 veya uzeri
- npm 10 veya uzeri

### 1. Projeyi alin

```bash
git clone https://github.com/KULLANICI_ADINIZ/mini-ifttt.git
cd mini-ifttt
```

### 2. Yerel ayarlari olusturun

```bash
cp .env.example .env
cp backend/.env.example backend/.env
```

`.env` icindeki PostgreSQL parolasini degistirin. Kullanacaginiz entegrasyonlar icin `backend/.env` alanlarini doldurun; kullanmayacaginiz alanlar bos kalabilir.

### 3. Backend altyapisini baslatin

```bash
docker compose up --build
```

Backend `http://localhost:8000`, Swagger arayuzu `http://localhost:8000/docs`, PostgreSQL `localhost:5432` ve MQTT `localhost:1883` uzerinde acilir.

### 4. Frontend'i baslatin

Yeni bir terminalde:

```bash
cd frontend
npm ci
npm run dev
```

Arayuzu `http://localhost:5173` adresinden acin.

## Manuel Kurulum

Docker olmadan backend calistirmak icin once yerel bir PostgreSQL ve istege bagli olarak Mosquitto kurun. Ardindan:

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Windows PowerShell aktivasyonu:

```powershell
.venv\Scripts\Activate.ps1
```

Frontend icin:

```bash
cd frontend
npm ci
npm run dev
```

## Ortam Degiskenleri

Gercek degerleri `backend/.env` icine yazin. Bu dosya Git tarafindan izlenmez.

| Degisken | Zorunluluk | Aciklama |
| --- | --- | --- |
| `DATABASE_URL` | Evet | SQLAlchemy PostgreSQL baglanti adresi |
| `CORS_ORIGINS` | Evet | Virgul ayrimli izinli frontend adresleri |
| `MQTT_BROKER_HOST` | MQTT icin | Broker host adi veya IP adresi |
| `MQTT_BROKER_PORT` | MQTT icin | Varsayilan `1883` |
| `GEMINI_API_KEY` | AI akislari icin | Gemini API anahtari |
| `OPENAI_API_KEY` | Gelecek OpenAI akislari icin | Mevcut kodda zorunlu degildir |
| `SMTP_EMAIL` | Mail gonderimi icin | Gonderici Gmail adresi |
| `SMTP_APP_PASSWORD` | Mail gonderimi icin | Gmail uygulama sifresi |
| `EMAIL_ADDRESS` | Mail kontrolu icin | IMAP ile kontrol edilen adres |
| `EMAIL_APP_PASSWORD` | Mail kontrolu icin | Gmail uygulama sifresi |
| `NOTION_API_TOKEN` | Notion icin | Notion integration tokeni |
| `NOTION_DATABASE_ID` | Notion icin | Hedef veritabani kimligi |
| `TRELLO_API_KEY` | Trello icin | Trello API anahtari |
| `TRELLO_API_TOKEN` | Trello icin | Trello kullanici tokeni |
| `TRELLO_LIST_ID` | Trello icin | Kartlarin eklenecegi liste |
| `TRELLO_BOARD_URL` | Istege bagli | Arayuzde gosterilecek pano adresi |
| `TELEGRAM_BOT_TOKEN` | Telegram icin | BotFather tarafindan verilen bot tokeni |
| `TELEGRAM_CHAT_ID` | Telegram icin | Bildirimlerin gidecegi sohbet kimligi |
| `GOOGLE_CALENDAR_TIMEZONE` | Istege bagli | Varsayilan `Europe/Istanbul` |

## Entegrasyon Kurulumu

### Telegram

1. BotFather ile bir bot olusturun.
2. Bot tokenini `TELEGRAM_BOT_TOKEN` alanina yazin.
3. Bota bir mesaj gonderin ve sohbet kimliginizi `TELEGRAM_CHAT_ID` olarak ayarlayin.

### Gemini

Gemini API anahtarinizi `GEMINI_API_KEY` alanina ekleyin. Arayuzde ChatGPT olarak adlandirilan mevcut ozet akislarinin da backend tarafinda Gemini uzerinden calistigini unutmayin.

### Gmail

Gmail hesabinda iki adimli dogrulamayi etkinlestirip bir uygulama sifresi olusturun. Normal hesap sifrenizi projeye yazmayin. Gonderim icin `SMTP_*`, gelen posta kontrolu icin `EMAIL_*` alanlarini kullanin.

### Notion

Bir internal integration olusturun, hedef veritabanini bu integration ile paylasin ve token ile veritabani kimligini `NOTION_API_TOKEN` / `NOTION_DATABASE_ID` alanlarina yazin.

### Trello

API anahtari, kullanici tokeni ve hedef liste kimligini `TRELLO_API_KEY`, `TRELLO_API_TOKEN` ve `TRELLO_LIST_ID` alanlarina yazin.

### Google Calendar ve Contacts

1. Google Cloud projesinde Calendar API ve People API'yi etkinlestirin.
2. Desktop App turunde OAuth 2.0 istemcisi olusturun.
3. Indirdiginiz dosyayi `backend/app/credentials.json` olarak yerlestirin.
4. Ilgili otomasyonu ilk calistirdiginizda tarayicida izin verin.

Uygulama yetkilendirme sonrasinda token dosyalarini `backend/app/` altinda olusturur. Bu dosyalar gizlidir ve Git'e eklenmez. Depodaki `credentials.example.json` yalnizca beklenen yapinin sablonudur.

### GitHub Webhook

Yerel backend'i HTTPS veren bir tunnel ile disariya acin. GitHub deposunda webhook payload URL'sini asagidaki uclardan birine ayarlayin ve event olarak **Issues** secin:

```text
POST /webhook/github/issues/telegram
POST /webhook/github/issues/trello
```

Bu demo endpoint'leri su anda GitHub imzasi dogrulamaz. Herkese acik kullanimdan once `X-Hub-Signature-256` dogrulamasi ekleyin.

## API Ozeti

| Yontem | Uc | Islev |
| --- | --- | --- |
| `GET` | `/` | Servis bilgisi |
| `GET` | `/health` | Backend ve scheduler durumu |
| `POST` | `/events` | Yeni otomasyon olayi gonderme |
| `POST` | `/rules` | Kural olusturma |
| `GET` | `/rules` | Kurallari listeleme |
| `GET` | `/rules/{id}` | Tek kural getirme |
| `PUT` | `/rules/{id}` | Kural guncelleme |
| `DELETE` | `/rules/{id}` | Kural silme |
| `POST` | `/webhook/incoming` | Genel webhook alma |
| `POST` | `/webhook/{webhook_id}` | Dinamik webhook alma |
| `POST` | `/webhook/github/issues/telegram` | Issue'u Telegram'a aktarma |
| `POST` | `/webhook/github/issues/trello` | Issue'dan Trello karti olusturma |
| `POST` | `/developer/send-webhook` | Baska sisteme webhook gonderme |

Tum semalar ve interaktif denemeler icin `http://localhost:8000/docs` adresini kullanin.

Ornek kural:

```bash
curl -X POST http://localhost:8000/rules \
  -H 'Content-Type: application/json' \
  -d '{"trigger":"temperature > 30","action":"telegram"}'
```

Ornek olay:

```bash
curl -X POST http://localhost:8000/events \
  -H 'Content-Type: application/json' \
  -d '{"event_name":"temperature","value":"35","source":"sensor-1","channel":"telegram"}'
```

## Ornek Demo Akislari

### Sicaklik uyarisi

1. Arayuzden `temperature > 30` tetikleyicili Telegram kurali olusturun.
2. `/events` ucuna degeri `35` olan olay gonderin.
3. Backend kural kosulunu kontrol eder ve Telegram bildirimi yollar.

### GitHub issue'dan Trello kartina

1. Trello ortam degiskenlerini tanimlayin.
2. Backend icin disaridan erisilebilir HTTPS adresi olusturun.
3. GitHub Issues webhook'unu `/webhook/github/issues/trello` ucuna baglayin.
4. Yeni issue acarak kartin hedef listede olustugunu gozlemleyin.

### Yeni kisiyi Notion'a aktarma

1. Google ve Notion kimlik bilgilerini ayarlayin.
2. Google Contacts izleme applet'ini baslatin.
3. Ilk calisma mevcut kisileri referans olarak kaydeder.
4. Sonradan eklenen kisi scheduler tarafindan bulunur ve Notion'a aktarilir.

## Test ve Kalite Kontrolleri

Frontend:

```bash
cd frontend
npm ci
npm run lint
npm run build
```

Backend sozdizimi kontrolu:

```bash
cd backend
python -m compileall app
```

Servis ayakta oldugunda:

```bash
curl http://localhost:8000/health
```

## Sorun Giderme

### Backend veritabanina baglanamiyor

- Docker servislerini `docker compose ps` ile kontrol edin.
- `.env` ve `backend/.env` parolalarinin birbiriyle uyumlu oldugunu dogrulayin.
- Eski volume farkli parolayla olusturulduysa veriyi koruyarak once parolayi duzeltin; volume silme isleminin tum yerel veritabanini silecegini unutmayin.

### MQTT baslatilamadi mesaji gorunuyor

MQTT kullanmiyorsaniz temel REST API calismaya devam eder. Kullaniyorsaniz broker'in ayakta oldugunu ve `MQTT_BROKER_HOST` / `MQTT_BROKER_PORT` degerlerini kontrol edin.

### Google OAuth `credentials.json bulunamadi` diyor

Dosyanin tam yolunun `backend/app/credentials.json` oldugunu kontrol edin. Ornek dosyayi gercek istemci bilgisi sanmayin; Google Cloud'dan indirilen OAuth dosyasi kullanilmalidir.

### CORS hatasi aliniyor

Frontend adresini `backend/.env` icindeki `CORS_ORIGINS` listesine ekleyip backend'i yeniden baslatin. Birden fazla adresi virgulle ayirin.

### Entegrasyon anahtari eksik

Kullanmadiginiz entegrasyonlar icin alanlari bos birakabilirsiniz. Bir akis ilgili servisi kullaniyorsa backend acik bir hata mesaji dondurur veya log'a yazar.

## Guvenlik

- `.env`, Google OAuth credentials ve token dosyalari Git tarafindan yok sayilir.
- Docker build context'i de ayni gizli dosyalari `.dockerignore` ile dislar.
- Ornek yapilandirma dosyalarinda gercek anahtar bulunmaz.
- API anahtari veya parola log'lara, ekran goruntulerine ve issue'lara eklenmemelidir.
- Bu proje demo halinde kullanici kimlik dogrulamasi, rate limiting ve webhook imza dogrulamasi icermez.
- Frontend'den girilen entegrasyon sifreleri demo akislarinda backend'e iletilebilir; uygulamayi cok kullanicili veya herkese acik hale getirmeden once sifreli bir secret vault tasarimi kullanilmalidir.

Ilk public yayin oncesinde gelistirme sirasinda kullanilan tum gercek anahtar ve tokenlari iptal edip yenileyin. Ayrintili kontrol listesi icin [SECURITY.md](SECURITY.md) dosyasina bakin.

## Proje Durumu

Bu depo bitirme projesinin calisan prototipidir. Servis katalogundaki yeni applet'ler, kimlik dogrulama, webhook imzalari, merkezi sir yonetimi, otomatik testler ve production deployment sonraki gelistirme alanlaridir.
