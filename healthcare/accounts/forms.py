# accounts/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser


class SignUpForm(UserCreationForm):
    """
    Sign Up form — different fields shown for Patient vs Doctor.
    Doctor fields: specialization, license_number, experience_years
    """

    email = forms.EmailField(
    required=True,
    max_length=254,
    label="Email Address",
    widget=forms.EmailInput(attrs={
        'class': 'form-input',
        'placeholder': 'Enter your registered email',
        'autocomplete': 'email'
    }),
    error_messages={
        'required': 'Please enter your email address.',
        'invalid': 'Enter a valid email address.'
    }
)
    first_name = forms.CharField(
        max_length=50, required=True,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=50, required=True,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'})
    )
    phone = forms.CharField(
        max_length=15, required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+91 99999 99999'})
    )
    role = forms.ChoiceField(
        choices=CustomUser.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-input', 'id': 'id_role'})
    )
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-input', 'type': 'date'})
    )

    # Doctor-only fields
    specialization = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Cardiology, Neurology'})
    )
    license_number = forms.CharField(
        max_length=50, required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Medical Council License No.'})
    )
    experience_years = forms.IntegerField(
        required=False, min_value=0, max_value=60,
        widget=forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Years of experience'})
    )

    class Meta:
        model = CustomUser
        fields = [
            'username', 'first_name', 'last_name', 'email',
            'phone', 'role', 'date_of_birth',
            'specialization', 'license_number', 'experience_years',
            'password1', 'password2'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Choose a username'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Create a strong password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Confirm your password'})

    def save(self, commit=True):
        user = super().save(commit=False)
        # Patients are auto-approved, Doctors need admin approval
        if user.role == 'patient':
            user.is_approved = True
        else:
            user.is_approved = False  # Doctor must wait for admin
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Your username'})
        self.fields['password'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Your password'})