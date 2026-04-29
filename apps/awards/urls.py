from django.urls import path
from . import views
app_name = 'awards'
urlpatterns = [
    path('', views.award_list, name='list'),
    path('create/<int:application_id>/', views.create_award, name='create'),
    path('<int:award_id>/mark-paid/', views.mark_paid, name='mark_paid'),
]
