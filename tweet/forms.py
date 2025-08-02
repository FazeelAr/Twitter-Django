from django import forms 
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import Tweet


class TweetForm(forms.ModelForm):
    text = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 mt-2 border rounded-lg focus:ring-2 bg-black focus:ring-blue-500 focus:border-blue-500',
            'placeholder': "What's happening?",
            'rows': 4
        }),
        required=True
    )
    
    photo = forms.ImageField(
        widget=forms.ClearableFileInput(attrs={
            'class': 'block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100',
            'accept': 'image/*'
        }),
        required=False
    )

    class Meta:
        model = Tweet
        fields = ['text', 'photo']


class UserRegisterationForm(UserCreationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 mt-2 border rounded-lg focus:ring-2 bg-black focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'Username'
        })
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-2 mt-2 border rounded-lg focus:ring-2 bg-black focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'Email address'
        })
    )
    
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 mt-2 border rounded-lg focus:ring-2 bg-black focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'Password'
        })
    )
    
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 mt-2 border rounded-lg focus:ring-2 bg-black focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'Confirm Password'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')




class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label=_("Username"),
        widget=forms.TextInput(attrs={
            'class': 'form-input block w-full border rounded-lg border-gray-300 shadow-sm focus:border-blue-500 bg-black focus:ring-blue-500',
            'placeholder': 'Enter your username',
            'autofocus': True
        })
    )
    
    password = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-input block w-full border rounded-lg border-gray-300 shadow-sm focus:border-blue-500 bg-black focus:ring-blue-500',
            'placeholder': 'Enter your password'
        }),
        strip=False
    )
    
    remember_me = forms.BooleanField(
        label=_("Remember me"),
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 rounded border-gray-300 text-blue-600 bg-black focus:ring-blue-500'
        })
    )

    error_messages = {
        'invalid_login': _(
            "Please enter a correct %(username)s and password. Note that both "
            "fields may be case-sensitive."
        ),
        'inactive': _("This account is inactive."),
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'autofocus': True})
