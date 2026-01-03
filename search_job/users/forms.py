from django import forms
from .models import User
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
import re
from django.contrib.auth.password_validation import validate_password
from .models import User


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["full_name", "email", "avatar_image"]


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Пароль", widget=forms.PasswordInput, min_length=8
    )
    password2 = forms.CharField(
        label="Повторите пароль", widget=forms.PasswordInput, min_length=8
    )

    class Meta:
        model = User
        fields = ("email", "full_name")

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if User.objects.filter(email=email).exists():
            raise ValidationError("Пользователь с таким email уже существует")

        return email

    def clean_full_name(self):
        full_name = self.cleaned_data.get("full_name")

        if len(full_name) < 3:
            raise ValidationError("Имя должно содержать минимум 3 символа")

        if len(full_name) > 70:
            raise ValidationError("Имя слишком длинное")

        return full_name

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2:
            if password1 != password2:
                raise ValidationError("Пароли не совпадают")

            # Django password validators (settings.py)
            validate_password(password1)

            if not re.search(r"\d", password1):
                raise ValidationError("Пароль должен содержать хотя бы одну цифру")

            if not re.search(r"[A-Za-z]", password1):
                raise ValidationError("Пароль должен содержать хотя бы одну букву")

            if not re.search(r'[!@#$%^&*(),.?":{}|<>-]', password1):
                raise ValidationError("Пароль должен содержать спецсимвол")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(label="Email", max_length=255)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput, min_length=8)

    def clean_email(self):
        return self.cleaned_data["email"].lower()

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            user = authenticate(email=email, password=password)

            if user is None:
                raise ValidationError("Неверный email или пароль")

            if not user.is_active:
                raise ValidationError("Аккаунт отключён")

            cleaned_data["user"] = user

        return cleaned_data
