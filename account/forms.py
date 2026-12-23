
from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from .models import Profile
from report.models import LGA, Ward


User = get_user_model()


class LoginForm(forms.Form):
    username = forms.CharField(
        label="",
        widget=forms.TextInput(attrs={
            'placeholder': _('Enter your username')
        })
    )

    password = forms.CharField(
        label="",
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Enter your password')
        })
    )


class UserRegistrationForm(forms.ModelForm):

    password = forms.CharField(
        label=_('Password'),
        widget=forms.PasswordInput()
    )

    password2 = forms.CharField(
        label=_('Repeat password'),
        widget=forms.PasswordInput()
    )

    lga = forms.ModelChoiceField(
        queryset=LGA.objects.filter(is_active=True),
        label=_('Local Government Area'),
        empty_label=_('Select your LGA'),
        widget=forms.Select(attrs={
            'id': 'id_lga'
        })
    )

    ward = forms.ModelChoiceField(
        queryset=Ward.objects.none(),
        label=_('Ward'),
        empty_label=_('Select your Ward'),
        widget=forms.Select(attrs={
            'id': 'id_ward'
        })
    )

    class Meta:
        model = get_user_model()
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        lga_id = self.data.get('lga')

        if lga_id:
            self.fields['ward'].queryset = Ward.objects.filter(
                lga_id=lga_id,
                is_active=True
            )

    def clean_password2(self):
        cd = self.cleaned_data

        if cd.get('password') != cd.get('password2'):
            raise forms.ValidationError(
                _("Passwords don't match.")
            )

        return cd['password2']

    def clean(self):
        cleaned_data = super().clean()

        lga = cleaned_data.get('lga')
        ward = cleaned_data.get('ward')

        if lga and ward and ward.lga_id != lga.id:
            self.add_error(
                'ward',
                _('The selected ward does not belong to this LGA.')
            )

        return cleaned_data



class UserEditForm(forms.ModelForm):

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
        ]

        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Enter your first name',
            }),

            'last_name': forms.TextInput(attrs={
                'placeholder': 'Enter your last name',
            }),

            'username': forms.TextInput(attrs={
                'placeholder': 'Enter your username',
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email address',
            }),
        }


class ProfileEditForm(forms.ModelForm):

    class Meta:
        model = Profile

        fields = [
            'phone_number',
            'photo',
        ]

        widgets = {
            'phone_number': forms.TextInput(attrs={
                'placeholder': 'Enter your phone number',
                'type': 'tel',
            }),

            'photo': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
            }),
        }