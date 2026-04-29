"""applications/forms.py"""
from django import forms
from .models import Application, Document

INPUT = 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-green-700 focus:border-transparent transition-all text-sm'

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class ApplicationStep1Form(forms.Form):
    personal_statement = forms.CharField(
        widget=forms.Textarea(attrs={'class': INPUT, 'rows': 6, 'placeholder': 'Describe your personal background and motivation…'}),
        min_length=50
    )
    why_deserve = forms.CharField(
        widget=forms.Textarea(attrs={'class': INPUT, 'rows': 4, 'placeholder': 'Explain why you deserve this scholarship…'}),
        min_length=30
    )

class ApplicationStep2Form(forms.Form):
    career_goals = forms.CharField(
        widget=forms.Textarea(attrs={'class': INPUT, 'rows': 4, 'placeholder': 'Describe your career goals and aspirations…'}),
        min_length=30
    )

class DocumentUploadForm(forms.Form):
    document_type = forms.ChoiceField(
        choices=Document.DocumentType.choices,
        widget=forms.Select(attrs={'class': INPUT}),
        required=True,
    )
    file = forms.FileField(
        widget=forms.FileInput(attrs={'class': INPUT}),
        required=True,
    )

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if not file.name.lower().endswith('.pdf'):
                raise forms.ValidationError("Only PDF files are allowed.")
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError("File size must not exceed 5MB.")
        return file
