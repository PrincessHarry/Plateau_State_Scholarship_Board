from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    path('apply/<slug:slug>/', views.apply, name='apply'),
    path('my/', views.my_applications, name='my_applications'),
    path('<int:pk>/', views.application_detail, name='detail'),
    # Admin
    path('admin/list/', views.admin_applications, name='admin_applications'),
    path('admin/<int:pk>/review/', views.review_application, name='review'),
    path('admin/export/csv/', views.export_applications_csv, name='export_csv'),
]
