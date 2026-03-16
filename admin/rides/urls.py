from django.urls import path
from . import views

app_name = 'rides'

urlpatterns = [
    # Service request pages
    path('request/', views.request_service, name='request_service'),
    path('request/ride/', views.request_ride, name='request_ride'),
    path('request/transport/', views.request_transport, name='request_transport'),
    path('request/delivery/', views.request_delivery, name='request_delivery'),
    path('request/rental/', views.request_rental, name='request_rental'),
    
    # Driver pages
    path('driver/', views.driver_dashboard, name='driver_dashboard'),
    path('driver/online/', views.driver_online, name='driver_online'),
    path('driver/offline/', views.driver_offline, name='driver_offline'),
    path('driver/rides/', views.driver_rides, name='driver_rides'),
    path('driver/earnings/', views.driver_earnings, name='driver_earnings'),
    path('driver/rating/', views.driver_rating, name='driver_rating'),
    
    # Vehicle management
    path('driver/vehicles/', views.vehicle_list, name='vehicle_list'),
    path('driver/vehicles/add/', views.add_vehicle, name='add_vehicle'),
    path('driver/vehicles/<int:vehicle_id>/', views.vehicle_detail, name='vehicle_detail'),
    path('driver/vehicles/<int:vehicle_id>/edit/', views.edit_vehicle, name='edit_vehicle'),
    path('driver/vehicles/<int:vehicle_id>/delete/', views.delete_vehicle, name='delete_vehicle'),
    path('driver/vehicles/<int:vehicle_id>/status/', views.update_vehicle_status, name='update_vehicle_status'),
    
    # Service preferences
    path('driver/preferences/', views.driver_preferences, name='driver_preferences'),
    path('driver/preferences/edit/', views.edit_preferences, name='edit_preferences'),
    
    # Ride tracking
    path('ride/<uuid:ride_id>/', views.ride_detail, name='ride_detail'),
    path('ride/<uuid:ride_id>/track/', views.track_ride, name='track_ride'),
    path('ride/<uuid:ride_id>/cancel/', views.cancel_ride, name='cancel_ride'),
    path('ride/<uuid:ride_id>/rate/', views.rate_ride, name='rate_ride'),
    
    # Service details
    path('service/<uuid:service_id>/', views.service_detail, name='service_detail'),
    path('service/<uuid:service_id>/update/', views.update_service_status, name='update_service_status'),
    
    # Map views
    path('map/', views.map_view, name='map_view'),
    path('map/drivers/', views.map_drivers_view, name='map_drivers'),
    path('map/vehicles/', views.map_vehicles_view, name='map_vehicles'),
    
    # Payment
    path('payment/<uuid:ride_id>/', views.payment_page, name='payment_page'),
    path('payment/<uuid:ride_id>/process/', views.process_payment, name='process_payment'),
    path('payment/success/', views.payment_success, name='payment_success'),
    path('payment/failed/', views.payment_failed, name='payment_failed'),
    
    # Support
    path('support/', views.support, name='support'),
    path('support/contact/', views.contact_support, name='contact_support'),
    path('support/faq/', views.faq, name='faq'),
    
    # Pusher authentication
    path('pusher/auth/', views.pusher_auth, name='pusher_auth'),
    
    # ===================== API ENDPOINTS =====================
    # Service API
    path('api/request-service/', views.api_request_service, name='api_request_service'),
    path('api/request-ride/', views.api_request_service, name='api_request_ride'),  # Alias for ride
    path('api/accept-service/', views.api_accept_service, name='api_accept_service'),
    path('api/reject-service/', views.api_reject_service, name='api_reject_service'),
    path('api/update-location/', views.api_update_vehicle_location, name='api_update_location'),
    
    # Location API
    path('api/nearby-vehicles/', views.api_nearby_vehicles, name='api_nearby_vehicles'),
    path('api/vehicle-types/', views.api_vehicle_types, name='api_vehicle_types'),
    
    # Ride Management API
    path('api/ride-status/', views.api_ride_status, name='api_ride_status'),
    path('api/calculate-fare/', views.api_calculate_fare, name='api_calculate_fare'),
    path('api/directions/', views.api_get_directions, name='api_directions'),
    
    # Ride Operations API
    path('api/cancel-ride/', views.api_cancel_ride, name='api_cancel_ride'),
    path('api/start-ride/', views.api_start_ride, name='api_start_ride'),
    path('api/complete-ride/', views.api_complete_ride, name='api_complete_ride'),
    path('api/rate-ride/', views.api_rate_ride, name='api_rate_ride'),
    
    # Driver API
    path('api/driver-stats/', views.api_driver_stats, name='api_driver_stats'),
    path('api/go-online/', views.api_go_online, name='api_go_online'),
    path('api/go-offline/', views.api_go_offline, name='api_go_offline'),
    
    # Location Services API
    path('api/search-location/', views.api_search_location, name='api_search_location'),
    path('api/geocode/', views.api_geocode, name='api_geocode'),
    path('api/reverse-geocode/', views.api_reverse_geocode, name='api_reverse_geocode'),
    
    # Fare API
    path('api/fare-estimate/', views.api_fare_estimate, name='api_fare_estimate'),
]