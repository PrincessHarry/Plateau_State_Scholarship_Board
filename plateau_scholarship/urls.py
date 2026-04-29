"""
Plateau State Digital Scholarship Portal - URL Configuration
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.dashboard import views as landing_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', landing_views.landing_page, name='landing'),
    path('accounts/', include('apps.accounts.urls')),
    path('scholarships/', include('apps.scholarships.urls')),
    path('applications/', include('apps.applications.urls')),
    path('reviews/', include('apps.reviews.urls')),
    path('awards/', include('apps.awards.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) \
  + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Admin site customization
admin.site.site_header = "Plateau State Scholarship Board"
admin.site.site_title = "Scholarship Admin"
admin.site.index_title = "Administration Panel"
