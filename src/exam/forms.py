from django import forms
from django.contrib.auth.forms import UserCreationForm, UsernameField
from .models import User

class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username",)
        field_classes = {"username": UsernameField}

    username = forms.CharField(
        label = "Username",
        max_length=30,
        validators=[]
    )
    email = forms.CharField(
        label = "E-mail"
    )
    password1 = forms.CharField(
        label = "Password",
        widget=forms.PasswordInput(),
        validators=[]
    )
    password2 = forms.CharField(
        label = "Confirm password",
        widget=forms.PasswordInput(),
        validators=[]
    )
