"""
accounts/forms.py
Authentication and Profile Forms
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, ApplicantProfile

INPUT_CLASS = 'w-full px-4 py-3 rounded-xl border border-gray-200 bg-white text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-green-700 focus:border-transparent transition-all duration-200 text-sm'

class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'First Name', 'autocomplete': 'given-name'}))
    last_name  = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Last Name',  'autocomplete': 'family-name'}))
    email      = forms.EmailField(widget=forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Email Address', 'autocomplete': 'email'}))
    phone_number = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': '08012345678', 'autocomplete': 'tel', 'type': 'tel'}))
    password1  = forms.CharField(widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Password', 'autocomplete': 'new-password'}))
    password2  = forms.CharField(widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Confirm Password', 'autocomplete': 'new-password'}))

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        user.role = CustomUser.Role.APPLICANT
        if commit:
            user.save()
            ApplicantProfile.objects.get_or_create(user=user)
        return user


class LoginForm(AuthenticationForm):
    username = forms.EmailField(widget=forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Email Address', 'autofocus': True, 'autocomplete': 'email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Password', 'autocomplete': 'current-password'}))


class ReviewerProfileForm(forms.ModelForm):
    """Personal info only — for reviewer/staff accounts."""
    class Meta:
        model = ApplicantProfile
        fields = ['date_of_birth', 'gender', 'lga', 'address', 'bio', 'profile_picture']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'gender': forms.Select(attrs={'class': 'form-input'}),
            'lga': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Local Government Area'}),
            'address': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }


class ApplicantProfileForm(forms.ModelForm):
    class Meta:
        model = ApplicantProfile
        fields = ['date_of_birth', 'gender', 'marital_status', 'state_of_origin', 'lga', 'address', 'nin', 'bio', 'profile_picture']
        widgets = {
            'date_of_birth':   forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'gender':          forms.Select(attrs={'class': 'form-input'}),
            'marital_status':  forms.Select(attrs={'class': 'form-input'}),
            'state_of_origin': forms.Select(attrs={'class': 'form-input'}),
            'lga':             forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Local Government Area'}),
            'address':         forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'nin':             forms.TextInput(attrs={'class': 'form-input', 'placeholder': '11-digit NIN', 'maxlength': '11'}),
            'bio':             forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }


class AcademicProfileForm(forms.ModelForm):
    class Meta:
        model = ApplicantProfile
        fields = ['institution', 'faculty', 'department', 'course_of_study', 'matric_number', 'current_level', 'cgpa', 'admission_year', 'expected_graduation_year']
        widgets = {
            'institution':              forms.TextInput(attrs={'class': 'form-input'}),
            'faculty':                  forms.TextInput(attrs={'class': 'form-input'}),
            'department':               forms.TextInput(attrs={'class': 'form-input'}),
            'course_of_study':          forms.TextInput(attrs={'class': 'form-input'}),
            'matric_number':            forms.TextInput(attrs={'class': 'form-input'}),
            'current_level':            forms.TextInput(attrs={'class': 'form-input', 'placeholder': '100L, 200L…'}),
            'cgpa':                     forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'min': '0', 'max': '5'}),
            'admission_year':           forms.NumberInput(attrs={'class': 'form-input'}),
            'expected_graduation_year': forms.NumberInput(attrs={'class': 'form-input'}),
        }


class BankingProfileForm(forms.ModelForm):
    class Meta:
        model = ApplicantProfile
        fields = ['bank_name', 'account_number', 'account_name']
        widgets = {
            'bank_name':      forms.TextInput(attrs={'class': 'form-input'}),
            'account_number': forms.TextInput(attrs={'class': 'form-input', 'maxlength': '10'}),
            'account_name':   forms.TextInput(attrs={'class': 'form-input'}),
        }


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'phone_number']
        widgets = {
            'first_name':   forms.TextInput(attrs={'class': 'form-input', 'autocomplete': 'given-name'}),
            'last_name':    forms.TextInput(attrs={'class': 'form-input', 'autocomplete': 'family-name'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '08012345678', 'autocomplete': 'tel', 'type': 'tel'}),
        }
