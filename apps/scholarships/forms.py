"""
scholarships/forms.py
"""
from django import forms
from .models import Scholarship


class ScholarshipForm(forms.ModelForm):
    application_start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'})
    )
    application_deadline = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'})
    )

    class Meta:
        model = Scholarship
        fields = [
            'title', 'description', 'scholarship_type', 'amount', 'slots',
            'status', 'min_cgpa', 'application_start_date', 'application_deadline',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
            'scholarship_type': forms.Select(attrs={'class': 'form-input'}),
            'amount': forms.NumberInput(attrs={'class': 'form-input'}),
            'slots': forms.NumberInput(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'min_cgpa': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
        }
