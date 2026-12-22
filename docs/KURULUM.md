# Kurulum ve yapılacaklar

Projeyi yeniden ayağa kaldırırken bu sırayla ilerleyin.

## 1. Yerelde çalıştır

- [ ] Docker Desktop'ı açın.
- [ ] [OpenRouter](https://openrouter.ai) hesabı açın, az miktarda kredi yükleyin ve harcama sınırı olan bir API anahtarı oluşturun.
- [ ] `cp backend/.env.example backend/.env` komutunu çalıştırın, `OPENAI_API_KEY` satırına OpenRouter anahtarını yazın (model ayarları hazır).
- [ ] `docker compose up -d --build` (8001 doluysa başına `BACKEND_PORT=8002` ekleyin).
- [ ] <http://localhost:8080> adresinde belirti değerlendirme ve tahlil analizini gerçek anahtarla deneyin.

## 2. Supabase (isteğe bağlı)

Eski Supabase projesi artık çalışmıyor. Uygulama **Supabase olmadan çalışır**; yalnızca sohbet mesajları kaydedilmez.
Kayıt istiyorsanız:

- [ ] Yeni bir Supabase projesi açın.
- [ ] SQL Editor'de `supabase/migrations` altındaki dosyaları tarih sırasıyla **hepsini** çalıştırın.
      İkinci dosya, mesajların herkese açık anahtarla okunmasını kapatır; atlamayın.
- [ ] Proje kökünde `.env` dosyasına `VITE_SUPABASE_URL` ve `VITE_SUPABASE_ANON_KEY` yazın (`.env.example`).
- [ ] `supabase/config.toml` içindeki `project_id` değerini yeni projeninkiyle değiştirin.
- [ ] Yeniden derleyin: `docker compose up -d --build`.

## 3. Yayına alma

- [ ] Frontend (ör. Vercel): `VITE_API_BASE` = backend adresiniz.
- [ ] Backend (ör. Render): `OPENAI_API_KEY`, `CORS_ORIGINS` = frontend adresiniz.
- [ ] Vekil sunucu arkasında istek sınırının kullanıcıları ayırabilmesi için uvicorn'u
      `--proxy-headers --forwarded-allow-ips=<vekil IP'si>` ile başlatın.

## 4. Gerçek kullanıcıya açmadan önce

- [ ] Kullanıcı girişi ekleyin (şu an yok).
- [ ] KVKK/GDPR: aydınlatma ve açık rıza metnini bir hukukçuya kontrol ettirin.
      Sağlık verisi yurt dışındaki bir servise (OpenRouter ve model sağlayıcısı) gönderiliyor.
- [ ] Sohbet kaydını açtıysanız bir saklama süresi ve silme yöntemi belirleyin (otomatik silme yok).
- [ ] Yapay zekâ yanıtlarını bir sağlık uzmanına inceletin.

## 5. Sonraki geliştirmeler

- [ ] Arayüz ve yapay zekâ yanıtları için İngilizce dil desteği (şu an yalnızca Türkçe).
- [ ] Fotoğraf ve taranmış PDF için metin tanıma (OCR).
- [ ] Sunucu oturumlarını kalıcı bir depoya taşıma (şu an bellekte).
- [ ] Sohbet açılınca sayfanın en alta kaymasını düzeltme.
