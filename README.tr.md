<div align="center">

# Medvice

**Yapay zekâ destekli belirti değerlendirme ve tahlil sonucu açıklama**

[English](README.md) · Türkçe

![Medvice ana sayfa](docs/screenshots/home.jpg)

</div>

> [!WARNING]
> Medvice **tıbbi cihaz değildir**. Tanı koymaz ve doktor muayenesinin yerini tutmaz.
> Acil durumlarda 112'yi arayın.

## Özellikler

- **Belirti değerlendirme**: üç adımlı form ve ardından yönlendirmeli sohbet
- **Tahlil analizi**: PDF rapor yükleyip sade dille açıklama alma
- Uyarı işaretleri için **acil durum bildirimleri**
- Tüm sistem için **Docker kurulumu**

| Belirti değerlendirme | Tahlil analizi |
|---|---|
| ![Belirti formu](docs/screenshots/symptom-assessment.jpg) | ![Tahlil analizi](docs/screenshots/lab-analysis.jpg) |

## Mimari

React + Vite arayüzü, FastAPI sunucusuna bağlanır; sunucu OpenRouter (veya OpenAI) API'yi çağırır.
Supabase ayarlanırsa sohbet mesajları ayrıca oraya kaydedilir (isteğe bağlı).

**Projeyi yeniden ayağa kaldıracaksanız:** [kurulum ve yapılacaklar listesi](docs/KURULUM.md).

## Docker ile hızlı başlangıç

Önce depoyu klonlayın:

```bash
git clone https://github.com/enestsc/Medvice.git
cd Medvice
```

```bash
cp backend/.env.example backend/.env   # sonra OPENAI_API_KEY satırına OpenRouter anahtarınızı yazın
docker compose up -d --build
```

<http://localhost:8080> adresini açın. API dokümanı: <http://localhost:8001/docs>.

Port doluysa:

```bash
BACKEND_PORT=8002 FRONTEND_PORT=8081 docker compose up -d --build
```

## Yerel geliştirme, ayarlar ve API

Ayrıntılar için [İngilizce README](README.md#local-development).

## Testler

```bash
cd backend && pip install -r requirements-dev.txt && pytest
```

```bash
npm run lint && npm run build
```

## Gizlilik ve bilinen sınırlar

- Kullanıcının girdiği sağlık verileri işlenmek üzere **dış bir yapay zekâ servisine (OpenRouter veya OpenAI) gönderilir**.
- Sohbet mesajları yalnızca Supabase ayarlanırsa saklanır; otomatik silme yoktur.
- Yalnızca metin içeren PDF desteklenir (tarama ve fotoğraf için OCR yok).
- Sunucu oturumları bellekte tutulur: yeniden başlatınca silinir, tek worker desteklenir.
- Kullanıcı girişi yoktur. İstek sınırı IP başına ve bellektedir.

Bu maddeler ve ilgili mevzuat (KVKK, GDPR) ele alınmadan gerçek hastalara açmayın.
