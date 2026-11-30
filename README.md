#  CYBERBOT - Yapay Zeka Destekli Siber Güvenlik Asistanı

Cyberbot, Google'ın Gemini Yapay Zeka modelini kullanarak son derece katı ve profesyonel bir siber güvenlik uzmanı gibi davranan, Django tabanlı güvenli bir web uygulamasıdır. "Önce Güvenlik" (Security-first) prensibiyle geliştirilmiş olup, ileri düzey kimlik doğrulama, güvenli oturum yönetimi ve API entegrasyonu süreçlerini içerir.

##  Temel Özellikler ve Güvenlik Önlemleri

* **Yapay Zeka Entegrasyonu:** Google `gemini-2.5-flash` modeli, özel "Sistem Talimatları" (Prompt Engineering) ile sadece siber güvenlik sorularına cevap verecek şekilde sınırlandırılmıştır.
* **İki Aşamalı Doğrulama (2FA):** Hesap güvenliğini sağlamak için Google Authenticator üzerinden TOTP (Zamana Dayalı Tek Kullanımlık Şifre) altyapısı kurulmuştur.
* **Kademeli Doğrulama (Step-up Auth):** Hesap silme gibi kritik işlemler, 2FA kodunun tekrar girilmesini zorunlu kılar.
* **Gelişmiş Form Doğrulama (Regex):** Arka planda çalışan katı şifre kuralları (büyük/küçük harf, rakam ve özel karakter zorunluluğu) bulunur.
* **Gizli Bilgi Yönetimi:** Django `SECRET_KEY`, `DEBUG` ve API anahtarları koddan ayrılmış, `.env` üzerinden okunur; üretimde güvenli çerez bayrakları otomatik açılır.
* **SQL Injection Koruması:** Django'nun yerleşik ORM sistemi sayesinde SQL enjeksiyonu saldırılarına karşı tam korumalıdır.
* **Asenkron Kullanıcı Deneyimi:** JavaScript Fetch API sayesinde sayfa yenilenmeden akıcı bir sohbet deneyimi sunar.
* **Özel Tasarım (UI/UX):** Bootstrap 5 ile kodlanmış, kaydırılabilir terminal ekranı ve cam efekti (glass-morphism) barındıran karanlık bir "Hacker Terminali" temasına sahiptir.

##  Kullanılan Teknolojiler

* **Backend (Arka Yüz):** Python, Django 4.2
* **Frontend (Ön Yüz):** HTML5, CSS3, JavaScript, Bootstrap 5
* **Yapay Zeka:** Google Generative AI SDK (`google-genai`)
* **Güvenlik:** `pyotp` (2FA için), `qrcode`
* **Veritabanı:** SQLite3

##  Kurulum ve Çalıştırma Rehberi

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları sırayla izleyin:

**1. Projeyi bilgisayarınıza indirin:**
```bash
git clone https://github.com/furkancarcabuk/cyberbot-ai-security.git
cd cyberbot-ai-security
```

**2. Sanal ortam (virtual environment) oluşturun ve aktif edin:**
```bash
python -m venv venv
source venv/bin/activate
```

**3. Gerekli kütüphaneleri yükleyin:**
```bash
pip install -r requirements.txt
```

**4. Çevresel Değişkenleri (API Anahtarı) Ayarlayın:**
* Proje ana dizinindeki `.env.example` dosyasının adını `.env` olarak değiştirin.
* İçine kendi Google Gemini API anahtarınızı ve rastgele bir Django gizli anahtarı yazın:
```env
GEMINI_API_KEY=sizin_api_anahtariniz_buraya_gelecek
DJANGO_SECRET_KEY=uretilen_rastgele_anahtar
DJANGO_DEBUG=True
```
* Gizli anahtar üretmek için:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
> Gizli anahtar ve `DEBUG` ayarı kodda tutulmaz, ortam değişkenlerinden okunur. `DEBUG` varsayılan olarak kapalıdır; kapalıyken oturum ve CSRF çerezleri yalnızca HTTPS üzerinden gönderilir.

**5. Veritabanını hazırlayın:**
```bash
python manage.py migrate
```

**6. Sunucuyu başlatın:**
```bash
python manage.py runserver 8080
```
*Tarayıcınızda `http://127.0.0.1:8080/` adresine giderek Cyberbot'u kullanmaya başlayabilirsiniz.*