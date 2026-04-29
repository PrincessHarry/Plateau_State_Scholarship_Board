from django.contrib import admin
from .models import Application, Document


class DocumentInline(admin.TabularInline):
    model = Document
    extra = 0
    readonly_fields = ['uploaded_at', 'file_size']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'scholarship', 'status', 'eligibility_passed', 'created_at']
    list_filter = ['status', 'scholarship', 'eligibility_passed']
    search_fields = ['applicant__email', 'applicant__first_name']
    inlines = [DocumentInline]
    readonly_fields = ['created_at', 'updated_at', 'eligibility_notes']


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['application', 'document_type', 'original_filename', 'uploaded_at']
    list_filter = ['document_type']
