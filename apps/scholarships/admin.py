from django.contrib import admin
from .models import Scholarship

@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ['title', 'scholarship_type', 'amount', 'slots', 'status', 'application_deadline']
    list_filter = ['status', 'scholarship_type']
    search_fields = ['title']
    prepopulated_fields = {'slug': ('title',)}
