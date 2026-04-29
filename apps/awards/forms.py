"""awards/forms.py"""
from django import forms
from .models import Award, Payment

class AwardForm(forms.ModelForm):
    class Meta:
        model = Award
        fields = ['amount', 'notes']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
