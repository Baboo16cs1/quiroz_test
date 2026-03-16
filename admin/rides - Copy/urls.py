from django.urls import path
from . import views

app_name = 'rides'

urlpatterns = [
    path('request/', views.request_ride_view, name='request_ride'),
    path('track/<uuid:ride_id>/', views.track_ride_view, name='track_ride'),
    path('history/', views.ride_history_view, name='ride_history'),
    
    # Driver URLs
    path('driver/', views.driver_dashboard_view, name='driver_dashboard'),
    path('driver/go-online/', views.driver_go_online_view, name='driver_go_online'),
    path('driver/go-offline/', views.driver_go_offline_view, name='driver_go_offline'),
    path('driver/accept-ride/', views.driver_accept_ride_view, name='driver_accept_ride'),
    
    # API Endpoints
    path('api/request-ride/', views.api_request_ride, name='api_request_ride'),
    path('api/accept-ride/', views.api_accept_ride, name='api_accept_ride'),
    path('api/reject-ride/', views.api_reject_ride, name='api_reject_ride'),
    path('api/update-location/', views.api_update_location, name='api_update_location'),
    path('api/ride-status/', views.api_ride_status, name='api_ride_status'),
    path('api/nearby-drivers/', views.api_nearby_drivers, name='api_nearby_drivers'),
    
    # Pusher Authentication
    path('pusher/auth/', views.pusher_auth, name='pusher_auth'),
]