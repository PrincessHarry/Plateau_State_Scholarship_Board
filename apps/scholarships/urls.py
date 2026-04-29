from django.urls import path
from . import views

app_name = 'scholarships'

urlpatterns = [
    path('', views.scholarship_list, name='list'),
    path('create/', views.scholarship_create, name='create'),
    path('<slug:slug>/', views.scholarship_detail, name='detail'),
    path('<slug:slug>/edit/', views.scholarship_edit, name='edit'),
]
