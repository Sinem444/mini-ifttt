# Guvenlik Politikasi

## Hassas Bilgiler

Bu proje API anahtarlarini, OAuth kimlik bilgilerini ve uygulama sifrelerini kaynak kodda tutmaz. Yerel sirlar `backend/.env` ve `backend/app/credentials.json` dosyalarinda saklanir. Google OAuth tarafindan uretilen `token.json`, `calendar_token.json` ve `google_contacts_token.json` dosyalari da yalnizca yerel ortamda kalir.

Bu dosyalar `.gitignore` ve `backend/.dockerignore` tarafindan dislanmistir. Ornek dosyalar gercek deger icermez.

## Ilk Yayin Oncesi Zorunlu Islem

Projenin gelistirme kopyasinda daha once gercek kimlik bilgileri kullanildiysa, dosyalar henuz GitHub'a gonderilmemis olsa bile asagidakileri iptal edip yeniden olusturun:

- OpenAI ve Gemini API anahtarlari
- Google OAuth istemci sirri ve uretilmis refresh tokenlari
- Notion integration tokeni
- Trello API tokeni
- Telegram bot tokeni
- Gmail uygulama sifresi

Bir sir Git gecmisine bir kez girdiyse onu daha sonraki commit'te silmek yeterli degildir. Sir iptal edilmeli ve depo gecmisinden ayrica temizlenmelidir.

## Guvenli Kontrol Listesi

Commit atmadan once:

```bash
git status --short
git ls-files | grep -E '(^|/)(\.env|credentials\.json|.*token.*\.json)$'
git grep -nE '(sk-[A-Za-z0-9_-]{20,}|GOCSPX-|gh[pousr]_[A-Za-z0-9_]{20,})'
```

Ilk komut degisiklikleri gosterir. Ikinci ve ucuncu komutlar normal durumda sonuc dondurmemelidir.

## Guvenlik Bildirimi

Bir acik bulursaniz herkese acik issue icinde anahtar, parola, token veya kisisel veri paylasmayin. Depo sahibiyle ozel bir kanal uzerinden iletisime gecin ve etkilenen kimlik bilgisini hemen iptal edin.

## Kapsam Notu

Bu proje yerel gelistirme ve bitirme projesi demosu icin tasarlanmistir. Herkese acik internete dagitmadan once kimlik dogrulama, webhook imza dogrulamasi, rate limiting, HTTPS ve sir yonetim servisi eklenmelidir.

