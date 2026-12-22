<div align="center">

# 🩺 Medvice

**Yapay zekâ destekli belirti değerlendirme ve tahlil raporu açıklama**

[![CI](https://github.com/enestsc/Medvice/actions/workflows/ci.yml/badge.svg)](https://github.com/enestsc/Medvice/actions/workflows/ci.yml)

[English](README.md) · **Türkçe**

<img src="docs/screenshots/home.png" alt="Medvice ana sayfa" width="100%">

</div>

> [!NOTE]
> Portfolyo projesidir; yayında değildir ve aktif geliştirilmiyor. **Tıbbi cihaz değildir**:
> tanı koymaz, doktorun yerini tutmaz. Acil durumda 112'yi arayın.

## Yönlendirmeli belirti değerlendirme

Kısa bir form temel bilgileri alır, ardından sohbet ek sorular sorar.

| Belirtileri anlatın | Sohbetle netleştirin |
|:---:|:---:|
| <img src="docs/screenshots/symptom-form.png" alt="Belirti formu, 2. adım"> | <img src="docs/screenshots/chat.png" alt="Takip sohbeti"> |

## Sade dille tahlil açıklaması

PDF raporu yükleyin, referans aralığı dışındaki değerlerin açıklamasını alın.

<img src="docs/screenshots/lab-result.png" alt="Tahlil analizi sonucu" width="100%">

## Telefonda da çalışır

<p align="center">
  <img src="docs/screenshots/mobile-home.png" alt="Mobil ana sayfa" width="28%">
  &nbsp;
  <img src="docs/screenshots/mobile-form.png" alt="Mobil belirti formu" width="28%">
  &nbsp;
  <img src="docs/screenshots/mobile-lab.png" alt="Mobil tahlil analizi" width="28%">
</p>

<sub>Görsellerdeki veriler uydurmadır. Yapay zekâ yanıtları gösterim amaçlı örnek metindir, gerçek model çıktısı değildir.</sub>

## Teknoloji

React, TypeScript, Vite, Tailwind CSS · FastAPI (Python) · OpenRouter · Docker Compose, GitHub Actions

## Güvenlik ve gizlilik

- Sağlık verileri ve istek içerikleri loglara yazılmaz
- İstek, dosya, metin ve oturum geçmişi için boyut sınırı
- IP başına istek sınırı ve sıkı CORS listesi
- Oturum kimliği adres satırında değil, başlıkta taşınır

Bilinen sınırlar: **kullanıcı girişi yoktur** ve sağlık verileri **dış bir yapay zekâ servisine gönderilir**.
Gerçek hastalara açmadan önce bunlar ve mevzuat (KVKK) ele alınmalıdır. Bkz. [SECURITY.md](SECURITY.md).

## Yerelde çalıştırma

```bash
git clone https://github.com/enestsc/Medvice.git
cd Medvice
cp backend/.env.example backend/.env   # OPENAI_API_KEY satırına OpenRouter anahtarınızı yazın
docker compose up -d --build
```

<http://localhost:8080> adresini açın. Kapatmak için `docker compose down`.
8001 doluysa komutun başına `BACKEND_PORT=8002` ekleyin.

Ayarlar ve API: [İngilizce README](README.md#run-it-locally) · Yeniden ayağa kaldırma listesi: [docs/KURULUM.md](docs/KURULUM.md)
