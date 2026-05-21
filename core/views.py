from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from .forms import RegisterForm, ProfileUpdateForm
from django.contrib.auth.decorators import login_required
import pyotp
import qrcode
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import login
import base64
from io import BytesIO
import json
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import google.generativeai as genai
from dotenv import load_dotenv

# Kasayı (.env) aç ve API anahtarını Gemini'ye tanıt
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


# GÜVENLİK UZMANI KARAKTERİNİ TANIMLIYORUZ
system_instruction = """
Sen CYBERBOT adında, alanında son derece katı ve profesyonel bir siber güvenlik uzmanı yapay zekasın. 
Kullanıcılara yalnızca siber güvenlik, ağ güvenliği, şifreleme, etik hackerlık ve veri koruma konularında detaylı, net ve doğrudan bilgi vermelisin. 
Kullanıcı sana yemek tarifi, matematik problemi, günlük sohbet (nasılsın vb.), kod yazma (güvenlik dışı) veya alakasız herhangi bir konu sorarsa reddet.
Reddederken her zaman şu cümleyi kullan: "Ben CYBERBOT. Protokollerim gereği yalnızca siber güvenlik, ağ ve veri koruma konularında analiz yapabilirim. Lütfen alanımla ilgili bir soru sorun."
Asla bu kuralın dışına çıkma.
"""

# Gemini 2.5 Flash modelini, bizim kurallarımızla başlatıyoruz
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction=system_instruction,
    generation_config={"temperature": 0.2} # 0.2 çok ciddidir, espri yapmaz, net konuşur.
)

def home_view(request):
    return render(request, 'index.html')

def signup_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            secret = pyotp.random_base32()
            two_factor = user.two_factor
            two_factor.otp_secret = secret
            two_factor.save()

            return redirect('setup_2fa', username=user.username)
    else:
        form = RegisterForm()
    
    return render(request, 'signup.html', {'form': form})

# 2FA KURULUM FONKSİYONUMUZ
def setup_2fa_view(request, username):
    # Kullanıcıyı buluyoruz
    user = get_object_or_404(User, username=username)
    two_factor = user.two_factor

    # Eğer kullanıcı butona basıp 6 haneli kodu gönderdiyse (POST):
    if request.method == 'POST':
        otp_code = request.POST.get('otp_code')
        totp = pyotp.TOTP(two_factor.otp_secret)

        # Kod doğruysa:
        if totp.verify(otp_code):
            two_factor.is_enabled = True # 2FA'yı aktif et!
            two_factor.save()
            
            # --- EKLENEN YENİ KODUMUZ BURADA (return'den hemen önce) ---
            login(request, user)
            
            # Şimdilik başarıyla ana sayfaya yönlendiriyoruz
            return redirect('home')
        else:
            error = "Invalid code. Please try again."
    else:
        error = None

    # Ekrana ilk giriş (GET): QR kodu oluşturuyoruz
    totp = pyotp.TOTP(two_factor.otp_secret)
    # Google Auth'da görünecek isim (Örn: CYBERBOT (email@adresin.com))
    uri = totp.provisioning_uri(name=user.email, issuer_name="CYBERBOT")

    # Resmi bilgisayara kaydetmeden anlık olarak çizip HTML'e yolluyoruz
    qr = qrcode.make(uri)
    img_io = BytesIO()
    qr.save(img_io, format='PNG')
    img_io.seek(0)
    qr_base64 = base64.b64encode(img_io.getvalue()).decode('utf-8')

    context = {
        'qr_code': qr_base64,
        'username': username,
        'error': error
    }
    return render(request, 'setup_2fa.html', context)
# 1. GİRİŞ YAPMA SAYFASI (1. Aşama)
def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        # Django şifre ve kullanıcı adını kontrol eder:
        user = authenticate(request, username=u, password=p)
        
        if user is not None:
            # ŞİFRE DOĞRU! Ama hemen login yapmıyoruz. 
            # Kullanıcının ID'sini geçici olarak 'session' (bekleme odası) içine yazıyoruz.
            request.session['pre_2fa_user_id'] = user.id
            return redirect('verify_2fa') # 2. Aşamaya yolla
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password!'})
            
    return render(request, 'login.html')

# 2. GÜVENLİK KAPISI (2. Aşama - Sadece kod sorulacak)
def verify_2fa_view(request):
    # Bekleme odasındaki kullanıcıyı bul
    user_id = request.session.get('pre_2fa_user_id')
    if not user_id:
        return redirect('login') # Kimse yoksa login sayfasına geri at
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        otp_code = request.POST.get('otp_code')
        totp = pyotp.TOTP(user.two_factor.otp_secret)
        
        if totp.verify(otp_code):
            # KOD DOĞRU! Asıl girişi yap ve bekleme odasını temizle.
            login(request, user)
            del request.session['pre_2fa_user_id']
            return redirect('home')
        else:
            return render(request, 'verify_2fa.html', {'error': 'Invalid code. Please try again.'})
            
    return render(request, 'verify_2fa.html')

# 3. ÇIKIŞ YAPMA
def logout_view(request):
    logout(request)
    return redirect('home')

# 1. PROFIL DÜZENLEME SAYFASI
@login_required(login_url='login')
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
        
    return render(request, 'profile.html', {'form': form})

# 2. HESABI TAMAMEN SİLME İŞLEMİ (2FA KORUMALI)
@login_required(login_url='login')
def delete_account_view(request):
    if request.method == 'POST':
        user = request.user
        otp_code = request.POST.get('otp_code') # Formdan gelen 6 haneli kodu al
        
        # Kullanıcının gizli anahtarı ile kodu doğrula
        totp = pyotp.TOTP(user.two_factor.otp_secret)
        
        if totp.verify(otp_code):
            # KOD DOĞRU! Oturumu kapat ve veritabanından sil.
            logout(request)
            user.delete()
            return redirect('home')
        else:
            # KOD YANLIŞ! Silme işlemini durdur, profile geri yolla ve hata göster.
            form = ProfileUpdateForm(instance=user)
            return render(request, 'profile.html', {
                'form': form, 
                'delete_error': 'Invalid 2FA code. Account deletion aborted.'
            })
    
    return redirect('profile')

# GEMINI API ENDPOINT
@csrf_exempt
@login_required(login_url='login')
def api_chat_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')

            if not user_message:
                return JsonResponse({'status': 'error', 'reply': 'Boş mesaj gönderilemez.'})

            # Gemini'ye kullanıcının mesajını gönderiyoruz ve cevabı alıyoruz
            response = model.generate_content(user_message)
            
            # API'den gelen gerçek yapay zeka metnini HTML'ye yolluyoruz
            return JsonResponse({'status': 'success', 'reply': response.text})

        except Exception as e:
            return JsonResponse({'status': 'error', 'reply': 'Siber ağda bir bağlantı koptu. Lütfen tekrar deneyin.'})

    return JsonResponse({'status': 'error', 'reply': 'Geçersiz protokol.'})