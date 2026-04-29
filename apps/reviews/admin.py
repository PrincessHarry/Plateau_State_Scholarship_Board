from django.contrib import admin
from .models import Review
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'reviewer', 'total_score', 'recommendation', 'reviewed_at']
    list_filter = ['recommendation']
