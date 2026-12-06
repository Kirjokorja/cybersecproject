from django import forms
from django.contrib.auth.forms import UserCreationForm, UsernameField
from .models import User

class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email")
        field_classes = {"username": UsernameField, "email": forms.EmailField}

    username = forms.CharField(
        label = "Username",
        max_length = 30,
        validators = []
    )
    password1 = forms.CharField(
        label = "Password",
        widget = forms.PasswordInput(),
        validators = []
    )
    password2 = forms.CharField(
        label = "Confirm password",
        widget = forms.PasswordInput(),
        validators = []
    )
    email = forms.EmailField(
        label = "E-mail",
        widget = forms.EmailInput(),
        max_length = 50
    )
