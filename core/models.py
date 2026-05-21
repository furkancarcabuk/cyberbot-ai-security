from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserTwoFactor(models.Model):
    # Varsayılan User modeli ile birebir (OneToOne) ilişki kuruyoruz.
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='two_factor')
    
    # Google Authenticator için gereken özel gizli anahtarı burada tutacağız
    otp_secret = models.CharField(max_length=32, blank=True, null=True)
    
    # Kullanıcı 2FA'yı kurdu mu? (Başlangıçta hayır)
    is_enabled = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - 2FA Durumu: {'Açık' if self.is_enabled else 'Kapalı'}"

# --- SİNYALLER  ---
# Yeni bir kullanıcı (User) kayıt olduğunda, ona otomatik olarak boş bir 2FA profili açar.
@receiver(post_save, sender=User)
def create_user_two_factor(sender, instance, created, **kwargs):
    if created:
        UserTwoFactor.objects.create(user=instance)