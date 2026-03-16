from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    
    path('dashboard/', views.index, name='dashboard'),

    # Profile
    path('dashboard/profile/', views.profile, name='profile'),
    
    # POST Update Profile Image
    path('dashboard/upload-profile-image/', views.upload_profile_image, name='upload_profile_image'),

    # POST Change Password
    path('dashboard/change-password/', views.change_password, name='change_password'),
    
    # POST Update Profile
    path('dashboard/update-profile/', views.update_profile, name='update_profile'),

    path('customer/', views.customer_dashboard, name='customer_dashboard'),
    path('driver/', views.driver_dashboard, name='driver_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('ride-history/', views.ride_history, name='ride_history'),
    path('earnings/', views.earnings, name='earnings'),
    path('users/', views.user_management, name='user_management'),
    path('rides/', views.ride_management, name='ride_management'),

    
]
