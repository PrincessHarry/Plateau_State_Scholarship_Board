"""reviews/forms.py"""
from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['academic_score', 'financial_need_score', 'merit_score', 'comment', 'recommendation']
        widgets = {
            'academic_score': forms.NumberInput(attrs={'class': 'form-input', 'min': 0, 'max': 40}),
            'financial_need_score': forms.NumberInput(attrs={'class': 'form-input', 'min': 0, 'max': 30}),
            'merit_score': forms.NumberInput(attrs={'class': 'form-input', 'min': 0, 'max': 30}),
            'comment': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
            'recommendation': forms.Select(attrs={'class': 'form-input'}),
        }
