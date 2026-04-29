from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('applicant/', views.applicant_home, name='applicant_home'),
    path('admin/', views.admin_home, name='admin_home'),
    path('reviewer/', views.reviewer_home, name='reviewer_home'),
    path('applications/<int:pk>/review/', views.application_review_page, name='review_application'),
    path('export/applications/', views.export_applications_csv, name='export_applications'),
    path('awards/<int:award_id>/disburse/', views.disburse_payment, name='disburse_payment'),
]
