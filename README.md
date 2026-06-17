# AI Destekli Akıllı Tarif Asistanı ve Diyet Planlama Platformu

Bu proje, kullanıcının buzdolabındaki veya mutfağındaki malzemelerden yola çıkarak kişiselleştirilmiş tarif önerileri, haftalık diyet planı ve alışveriş listesi oluşturan yapay zekâ destekli bir web platformudur.

Proje, Fırat Üniversitesi Teknoloji Fakültesi Yazılım Mühendisliği bitirme projesi kapsamında geliştirilmiştir.

## Proje Amacı

Projenin temel amacı, kullanıcıların mevcut malzemelerini daha verimli kullanmasını sağlamak, sağlıklı beslenme süreçlerini desteklemek ve kişisel hedeflere göre tarif/diyet önerileri sunmaktır.

Sistem; kullanıcının yüklediği yemek veya malzeme fotoğrafını analiz eder, görselden malzeme listesi çıkarır, kullanıcı profiline göre kişiselleştirilmiş tarif üretir, haftalık diyet planı oluşturur ve bu plana uygun alışveriş listesi hazırlar.

## Temel Özellikler

* Kullanıcı kayıt ve giriş sistemi
* JWT tabanlı oturum yönetimi
* Kullanıcı profili oluşturma
* Yaş, kilo, boy, hedef, diyet tipi ve alerji bilgisi kaydetme
* BMI hesaplama
* Günlük kalori takibi
* Günlük su tüketimi takibi
* Görselden malzeme tanıma
* Gemini API ile yapay zekâ destekli tarif üretimi
* Alerji ve diyet tercihine göre kişiselleştirilmiş tarif oluşturma
* Haftalık diyet planı oluşturma
* Haftalık plana göre alışveriş listesi üretme
* Kullanıcıya özel tarif, plan ve alışveriş listesi geçmişi
* PWA desteği
* Service worker ile frontend statik dosyalarını önbelleğe alma
* API hata/kota durumları için fallback mekanizmaları

## Kullanılan Teknolojiler

### Frontend

* React
* Vite
* CSS
* PWA Manifest
* Service Worker

### Backend

* Python
* FastAPI
* SQLAlchemy
* Pydantic
* Uvicorn
* JWT Authentication
* Passlib / Bcrypt

### Veritabanı

* SQLite

### Yapay Zekâ ve Harici API

* Google Gemini API
* Gemini Vision ile görsel malzeme analizi
* Gemini LLM ile tarif ve diyet planı üretimi

## Sistem Mimarisi

Proje üç ana katmandan oluşmaktadır:

1. **Frontend Katmanı:**
   Kullanıcı arayüzünün bulunduğu React tabanlı web uygulamasıdır. Kullanıcı kayıt/giriş, profil yönetimi, tarif görüntüleme, haftalık plan ve alışveriş listesi ekranları bu katmanda yer alır.

2. **Backend Katmanı:**
   FastAPI ile geliştirilmiştir. Kullanıcı yönetimi, veritabanı işlemleri, dosya yükleme, yapay zekâ servisleriyle iletişim ve REST API endpointleri bu katmanda bulunur.

3. **Veritabanı Katmanı:**
   SQLite kullanılmıştır. Kullanıcı bilgileri, profiller, tarif geçmişi, haftalık diyet planları, alışveriş listeleri ve takip verileri burada saklanır.

## Proje Dizin Yapısı

```text
ai-diet-assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── services/
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   │   ├── manifest.webmanifest
│   │   ├── sw.js
│   │   └── logo.svg
│   │
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   │
│   ├── .env.example
│   └── package.json
│
├── docs/
├── .gitignore
└── README.md
```

## Kurulum

### 1. Projeyi klonlama

```bash
git clone <repository-link>
cd ai-diet-assistant
```

### 2. Backend kurulumu

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

Backend klasöründe `.env` dosyası oluşturulmalı ve aşağıdaki bilgiler eklenmelidir:

```env
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

Backend çalıştırma:

```bash
python -m uvicorn app.main:app --reload
```

Backend varsayılan olarak şu adreste çalışır:

```text
http://127.0.0.1:8000
```

Swagger API dokümantasyonu:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend kurulumu

Yeni terminal açılır:

```bash
cd frontend
npm install
npm run dev
```

Frontend varsayılan olarak şu adreste çalışır:

```text
http://localhost:5173
```

Production build almak için:

```bash
npm run build
npm run preview
```

Preview adresi genellikle:

```text
http://localhost:4173
```

## API Endpointleri

### Auth

* `POST /auth/register`
  Yeni kullanıcı kaydı oluşturur.

* `POST /auth/login`
  Kullanıcı girişi yapar ve JWT token döndürür.

* `GET /auth/me`
  Token üzerinden mevcut kullanıcı bilgisini getirir.

### Profile

* `POST /save-profile/`
  Kullanıcı profilini kaydeder veya günceller.

* `GET /get-profile/{user_id}`
  Kullanıcının profil bilgilerini getirir.

### Upload ve Tarif

* `POST /upload/`
  Kullanıcının yüklediği görseli analiz eder, malzemeleri çıkarır ve tarif üretir.

* `GET /get-recipes/{user_id}`
  Kullanıcıya ait tarif geçmişini getirir.

### Diyet Planı

* `POST /diet-plan/`
  Kullanıcının malzemelerine ve profiline göre haftalık diyet planı oluşturur.

* `GET /diet-plans/history/{user_id}`
  Kullanıcıya ait haftalık diyet planı geçmişini getirir.

### Alışveriş Listesi

* `POST /shopping-list/`
  Haftalık diyet planına ve mevcut malzemelere göre alışveriş listesi oluşturur.

* `GET /shopping-list/history/{user_id}`
  Kullanıcıya ait alışveriş listesi geçmişini getirir.

### Takip Sistemi

* `POST /update-calories/`
  Günlük kalori değerini günceller.

* `POST /update-water/`
  Günlük su tüketimini günceller.

## Yapay Zekâ Kullanımı

Projede Google Gemini API kullanılmıştır.

Gemini API şu amaçlarla kullanılmıştır:

* Görselden malzeme tespiti
* Kullanıcının malzemelerine göre tarif üretimi
* Kullanıcı hedefi, diyet tipi ve alerji bilgisine göre kişiselleştirme
* Haftalık diyet planı oluşturma

Gemini API kota veya yoğunluk hatası verdiğinde sistemin tamamen durmaması için fallback mekanizmaları geliştirilmiştir. Böylece demo sırasında kullanıcı deneyimi kesilmeden sistem örnek tarif veya haftalık plan üretebilir.

## PWA Desteği

Frontend arayüzü Progressive Web App özellikleri ile desteklenmiştir.

Eklenen PWA bileşenleri:

* `manifest.webmanifest`
* `logo.svg`
* `sw.js`
* theme-color meta etiketi
* mobil web app meta etiketleri
* production ortamında service worker kaydı

Service worker sadece frontend statik dosyalarını cache’ler. Kullanıcıya özel backend API istekleri cache dışında bırakılmıştır.

## Veritabanında Tutulan Veriler

* Kullanıcı bilgileri
* Profil bilgileri
* BMI değeri
* Günlük kalori ve su takibi
* Kaydedilen tarifler
* Haftalık diyet planları
* Alışveriş listeleri
* Oluşturma tarihleri ve geçmiş kayıtları

## Demo Akışı

1. Kullanıcı kayıt olur.
2. Kullanıcı giriş yapar.
3. Profil bilgilerini girer.
4. Buzdolabı veya malzeme fotoğrafı yükler.
5. Sistem görselden malzemeleri tespit eder.
6. Gemini API ile kişiselleştirilmiş tarif oluşturulur.
7. Kullanıcı haftalık diyet planı oluşturur.
8. Sistem haftalık plana göre alışveriş listesi üretir.
9. Kullanıcı çıkış yapıp tekrar giriş yaptığında kendi verilerini görür.
10. Swagger üzerinden backend API endpointleri gösterilir.
11. Veritabanındaki kullanıcı, profil, tarif, plan ve alışveriş listesi kayıtları gösterilir.

## AI Tools Usage

Bu projenin geliştirme sürecinde üretken yapay zekâ araçlarından destek alınmıştır.

Kullanılan araçlar:

* ChatGPT
* Google Gemini API

Kullanım amaçları:

* Kod hatalarının analiz edilmesi
* Backend ve frontend mimarisinin düzenlenmesi
* FastAPI endpointlerinin geliştirilmesi
* React arayüzündeki state yönetiminin düzeltilmesi
* README ve rapor taslağı hazırlanması
* Gemini API ile görsel analiz, tarif üretimi ve diyet planı üretimi

İnsan tarafından yapılan geliştirmeler:

* Proje fikrinin uygulanması
* Gereksinimlerin yorumlanması
* Kodların projeye entegre edilmesi
* Test işlemleri
* Hataların terminal logları üzerinden doğrulanması
* Arayüz ve kullanıcı deneyiminin düzenlenmesi
* Veritabanı testleri
* Demo akışının hazırlanması

## Gelecek Çalışmalar

* Nutritionix, Edamam veya Open Food Facts gibi ek besin değeri API’lerinin entegre edilmesi
* SQLite yerine PostgreSQL veya Supabase kullanılması
* Frontend bileşenlerinin daha modüler hale getirilmesi
* Mobil arayüzün daha detaylı iyileştirilmesi
* Kullanıcılara günlük/haftalık grafikler sunulması
* Diyet planlarının PDF olarak dışa aktarılması
* Daha gelişmiş alerji ve besin kısıtı kontrol sistemi
