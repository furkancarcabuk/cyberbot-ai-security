from django import forms
from django.contrib.auth.models import User
import re 
from django.core.exceptions import ValidationError

class RegisterForm(forms.ModelForm):
    # Şifre alanını gizli (password) ve iki kez girilecek
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}), label="Confirm Password")

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}),
            'email': forms.EmailInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}),
        }
    def clean_password(self):
        password = self.cleaned_data.get('password')

        # Eğer password varsa (boş değilse) bu testleri yap
        if password:
            if len(password) < 8:
                raise ValidationError("Password must be at least 8 characters long.")
            if not re.search(r'[A-Z]', password):
                raise ValidationError("Password must contain at least one uppercase letter.")
            if not re.search(r'[a-z]', password):
                raise ValidationError("Password must contain at least one lowercase letter.")
            if not re.search(r'[0-9]', password):
                raise ValidationError("Password must contain at least one number.")
            if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
                raise ValidationError("Password must contain at least one special character (!@#$ vb.).")

        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password != password_confirm:
            raise forms.ValidationError("Şifreler eşleşmiyor!")
        return cleaned_data
       
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}),
            'email': forms.EmailInput(attrs={'class': 'form-control bg-transparent text-white border-secondary rounded-0'}),
        }

    
    def __init__(self, *args, **kwargs):
        super(ProfileUpdateForm, self).__init__(*args, **kwargs)
        self.fields['first_name'].required = True # İsim zorunlu
        self.fields['last_name'].required = True  # Soyisim zorunlu
        self.fields['email'].required = True      # E-posta zorunlu