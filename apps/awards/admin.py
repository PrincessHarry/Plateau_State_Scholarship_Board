from django.contrib import admin
from .models import Award, Payment

@admin.register(Award)
class AwardAdmin(admin.ModelAdmin):
    list_display = ['application', 'amount', 'award_date', 'award_letter_generated']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['award', 'status', 'payment_date', 'processed_by']
    list_filter = ['status']
