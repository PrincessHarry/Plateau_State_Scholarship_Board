from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, ApplicantProfile


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['email', 'full_name', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-date_joined']
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone_number')}),
    )


@admin.register(ApplicantProfile)
class ApplicantProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'institution', 'state_of_origin', 'cgpa', 'profile_completion']
    list_filter = ['state_of_origin', 'gender']
    search_fields = ['user__email', 'user__first_name', 'institution']
