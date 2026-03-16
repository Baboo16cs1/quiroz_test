from django.urls import path
from . import views

app_name = 'inquiry'

urlpatterns = [
    path('inquiry-submit', views.inquiry_submit, name='inquiry-submit'),
    path('get-inquiry/<int:inquiry_id>/', views.inquiry_popup, name='get-inquiry'),
    path('update-inquiry-status/', views.update_inquiry_status, name='update-inquiry-status'),
]