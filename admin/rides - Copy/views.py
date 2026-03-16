from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
import json
import uuid

from .models import Ride, RideRequest, Vehicle, DriverLocation, RideTracking,DriverServicePreference,VehicleType,ServiceRequest
from userauth.models import User, Profile
from .services import RideService, NotificationService, LocationService ,EnhancedLocationService, EnhancedRideService, EnhancedNotificationService, VehicleService # ← Fixed import

@login_required
def request_ride_view(request):
    """Customer view to request a ride"""
    if request.user.user_type != 'customer':
        messages.error(request, 'Only customers can request rides')
        return redirect('dashboard:dashboard')
    
    context = {
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'PUSHER_KEY': settings.PUSHER_KEY,
        'PUSHER_CLUSTER': settings.PUSHER_CLUSTER,
    }
    
    return render(request, 'front_dashboard/rides/request_ride.html', context)

@login_required
def track_ride_view(request, ride_id):
    """Track an ongoing ride"""
    try:
        ride = Ride.objects.get(id=ride_id, customer=request.user)
    except Ride.DoesNotExist:
        messages.error(request, 'Ride not found')
        return redirect('dashboard:dashboard')
    
    context = {
        'ride': ride,
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'PUSHER_KEY': settings.PUSHER_KEY,
        'PUSHER_CLUSTER': settings.PUSHER_CLUSTER,
    }
    
    return render(request, 'rides/track_ride.html', context)

@login_required
def ride_history_view(request):
    """View ride history"""
    if request.user.user_type == 'customer':
        rides = Ride.objects.filter(customer=request.user).order_by('-requested_at')
    elif request.user.user_type == 'driver':
        rides = Ride.objects.filter(driver=request.user).order_by('-requested_at')
    else:
        rides = Ride.objects.none()
    
    context = {
        'rides': rides,
    }
    
    return render(request, 'front_dashboard/rides/ride_history.html', context)

@login_required
def driver_dashboard_view(request):
    """Driver dashboard"""
    if request.user.user_type != 'driver':
        messages.error(request, 'Only drivers can access this page')
        return redirect('dashboard:dashboard')
    
    # Get driver location
    driver_location = DriverLocation.objects.filter(driver=request.user).first()
    
    # Get active ride
    active_ride = Ride.objects.filter(
        driver=request.user,
        status__in=['accepted', 'arrived', 'started']
    ).first()
    
    # Get recent ride requests
    recent_requests = RideRequest.objects.filter(
        driver=request.user
    ).order_by('-sent_at')[:10]
    
    context = {
        'driver_location': driver_location,
        'active_ride': active_ride,
        'recent_requests': recent_requests,
        'PUSHER_KEY': settings.PUSHER_KEY,
        'PUSHER_CLUSTER': settings.PUSHER_CLUSTER,
    }
    
    return render(request, 'rides/driver_dashboard.html', context)

@login_required
def driver_go_online_view(request):
    """Driver go online view"""
    if request.user.user_type != 'driver':
        return JsonResponse({'success': False, 'error': 'Only drivers can go online'})
    
    # Create or update driver location
    driver_location, created = DriverLocation.objects.update_or_create(
        driver=request.user,
        defaults={
            'is_online': True,
            'last_updated': timezone.now()
        }
    )
    
    # Update driver profile
    request.user.profile.is_online = True
    request.user.profile.save()
    
    messages.success(request, 'You are now online and available for rides')
    return redirect('rides:driver_dashboard')

@login_required
def driver_go_offline_view(request):
    """Driver go offline view"""
    if request.user.user_type != 'driver':
        return JsonResponse({'success': False, 'error': 'Only drivers can go offline'})
    
    # Update driver location
    DriverLocation.objects.filter(driver=request.user).update(is_online=False)
    
    # Update driver profile
    request.user.profile.is_online = False
    request.user.profile.save()
    
    messages.success(request, 'You are now offline')
    return redirect('rides:driver_dashboard')

@login_required
def driver_accept_ride_view(request):
    """Driver accept ride view (for form submission)"""
    if request.user.user_type != 'driver':
        messages.error(request, 'Only drivers can accept rides')
        return redirect('dashboard:dashboard')
    
    if request.method == 'POST':
        ride_id = request.POST.get('ride_id')
        
        if ride_id:
            ride, message = RideService.accept_ride(ride_id, request.user.id)
            if ride:
                messages.success(request, 'Ride accepted successfully')
                return redirect('rides:driver_dashboard')
            else:
                messages.error(request, message)
    
    return redirect('rides:driver_dashboard')

# ============ API ENDPOINTS ============

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_request_ride(request):
    """API endpoint for customer to request a ride"""
    if request.user.user_type != 'customer':
        return JsonResponse({'success': False, 'error': 'Only customers can request rides'})
    
    try:
        data = json.loads(request.body)
        
        # Validate required fields
        required_fields = ['pickup_address', 'pickup_lat', 'pickup_lng', 
                          'dropoff_address', 'dropoff_lat', 'dropoff_lng',
                          'distance_km', 'eta_minutes', 'fare']
        
        for field in required_fields:
            if field not in data:
                return JsonResponse({'success': False, 'error': f'Missing field: {field}'})
        
        # Create ride using service
        ride, ride_requests = RideService.create_ride(request.user, data)
        
        if ride.status == 'no_drivers':
            return JsonResponse({
                'success': False,
                'error': 'No drivers available in your area',
                'ride_id': str(ride.id)
            })
        
        return JsonResponse({
            'success': True,
            'ride_id': str(ride.id),
            'drivers_notified': len(ride_requests),
            'message': f'Ride request sent to {len(ride_requests)} drivers'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_accept_ride(request):
    """API endpoint for driver to accept a ride"""
    if request.user.user_type != 'driver':
        return JsonResponse({'success': False, 'error': 'Only drivers can accept rides'})
    
    try:
        data = json.loads(request.body)
        ride_id = data.get('ride_id')
        
        if not ride_id:
            return JsonResponse({'success': False, 'error': 'Missing ride_id'})
        
        # Accept ride using service
        ride, message = RideService.accept_ride(ride_id, request.user.id)
        
        if ride:
            return JsonResponse({
                'success': True,
                'ride_id': str(ride.id),
                'customer_name': ride.customer.get_full_name() or ride.customer.username,
                'pickup_address': ride.pickup_address,
                'message': message
            })
        else:
            return JsonResponse({'success': False, 'error': message})
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_reject_ride(request):
    """API endpoint for driver to reject a ride"""
    if request.user.user_type != 'driver':
        return JsonResponse({'success': False, 'error': 'Only drivers can reject rides'})
    
    try:
        data = json.loads(request.body)
        ride_request_id = data.get('ride_request_id')
        
        if not ride_request_id:
            return JsonResponse({'success': False, 'error': 'Missing ride_request_id'})
        
        # Update ride request status
        ride_request = RideRequest.objects.get(id=ride_request_id, driver=request.user)
        ride_request.status = 'rejected'
        ride_request.responded_at = timezone.now()
        ride_request.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Ride request rejected'
        })
            
    except RideRequest.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Ride request not found'})
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_update_location(request):
    """API endpoint for driver to update location"""
    if request.user.user_type != 'driver':
        return JsonResponse({'success': False, 'error': 'Only drivers can update location'})
    
    try:
        data = json.loads(request.body)
        lat = data.get('lat')
        lng = data.get('lng')
        heading = data.get('heading')
        speed = data.get('speed')
        accuracy = data.get('accuracy')
        
        if not lat or not lng:
            return JsonResponse({'success': False, 'error': 'Missing lat/lng'})
        
        # Update driver location
        driver_location, created = DriverLocation.objects.update_or_create(
            driver=request.user,
            defaults={
                'latitude': lat,
                'longitude': lng,
                'heading': heading,
                'speed': speed,
                'accuracy': accuracy,
                'is_online': True,
                'last_updated': timezone.now()
            }
        )
        
        # If driver has active ride, notify customer
        active_ride = Ride.objects.filter(
            driver=request.user,
            status__in=['accepted', 'arrived', 'started']
        ).first()
        
        if active_ride:
            # Calculate ETA
            eta_minutes = LocationService.calculate_eta(
                lat, lng,
                active_ride.pickup_latitude, active_ride.pickup_longitude
            ) if active_ride.status == 'accepted' else LocationService.calculate_eta(
                lat, lng,
                active_ride.dropoff_latitude, active_ride.dropoff_longitude
            )
            
            # Send location update to customer
            NotificationService.send_driver_location_update(
                active_ride.customer.id,
                {
                    'driver_id': request.user.id,
                    'ride_id': str(active_ride.id),
                    'lat': lat,
                    'lng': lng,
                    'heading': heading,
                    'speed': speed,
                    'eta_minutes': eta_minutes
                }
            )
        
        return JsonResponse({
            'success': True,
            'message': 'Location updated',
            'lat': lat,
            'lng': lng
        })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
def api_ride_status(request):
    """API endpoint to get ride status"""
    ride_id = request.GET.get('ride_id')
    
    if not ride_id:
        return JsonResponse({'success': False, 'error': 'Missing ride_id'})
    
    try:
        ride = Ride.objects.get(id=ride_id)
        
        # Check if user has permission to view this ride
        if ride.customer != request.user and ride.driver != request.user:
            return JsonResponse({'success': False, 'error': 'Permission denied'})
        
        return JsonResponse({
            'success': True,
            'ride_id': str(ride.id),
            'status': ride.status,
            'driver_name': ride.driver.get_full_name() if ride.driver else None,
            'pickup_address': ride.pickup_address,
            'dropoff_address': ride.dropoff_address,
            'fare': float(ride.total_fare) if ride.total_fare else None,
            'requested_at': ride.requested_at.isoformat() if ride.requested_at else None,
            'accepted_at': ride.accepted_at.isoformat() if ride.accepted_at else None,
            'started_at': ride.started_at.isoformat() if ride.started_at else None,
            'completed_at': ride.completed_at.isoformat() if ride.completed_at else None,
        })
        
    except Ride.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Ride not found'})
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
def api_nearby_drivers(request):
    """API endpoint to get nearby drivers"""
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    radius_km = request.GET.get('radius', 5)
    
    if not lat or not lng:
        return JsonResponse({'success': False, 'error': 'Missing lat/lng'})
    
    try:
        nearby_drivers = LocationService.get_nearby_drivers(
            float(lat), float(lng), float(radius_km)
        )
        
        drivers_list = []
        for driver_info in nearby_drivers[:10]:  # Limit to 10 drivers
            driver = driver_info['driver']
            driver_location = driver_info['driver_location']
            vehicle = driver_info['vehicle']
            
            drivers_list.append({
                'driver_id': driver.id,
                'driver_name': driver.get_full_name() or driver.username,
                'rating': float(driver.profile.average_rating) if hasattr(driver, 'profile') else 4.5,
                'distance_km': driver_info['distance_km'],
                'lat': float(driver_location.latitude),
                'lng': float(driver_location.longitude),
                'vehicle_info': f"{vehicle.year} {vehicle.make} {vehicle.model}" if vehicle else "No vehicle",
                'is_online': driver_location.is_online,
            })
        
        return JsonResponse({
            'success': True,
            'drivers': drivers_list,
            'count': len(drivers_list)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@csrf_exempt
def pusher_auth(request):
    """Pusher authentication endpoint"""
    from django.conf import settings
    import pusher
    import json
    
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    try:
        data = json.loads(request.body)
        channel_name = data.get('channel_name')
        socket_id = data.get('socket_id')
        
        # Initialize Pusher for authentication
        pusher_client = pusher.Pusher(
            app_id=settings.PUSHER_APP_ID,
            key=settings.PUSHER_KEY,
            secret=settings.PUSHER_SECRET,
            cluster=settings.PUSHER_CLUSTER,
            ssl=True
        )
        
        user_id = str(request.user.id)
        
        # Check channel permissions
        if channel_name.startswith('private-driver-'):
            # Verify user is a driver and owns the channel
            channel_driver_id = channel_name.replace('private-driver-', '')
            if request.user.user_type == 'driver' and str(request.user.id) == channel_driver_id:
                auth = pusher_client.authenticate(
                    channel=channel_name,
                    socket_id=socket_id
                )
                return JsonResponse(auth)
        
        elif channel_name.startswith('private-customer-'):
            # Verify user is a customer and owns the channel
            channel_customer_id = channel_name.replace('private-customer-', '')
            if request.user.user_type == 'customer' and str(request.user.id) == channel_customer_id:
                auth = pusher_client.authenticate(
                    channel=channel_name,
                    socket_id=socket_id
                )
                return JsonResponse(auth)
        
        elif channel_name.startswith('presence-'):
            # Presence channels require user info
            auth = pusher_client.authenticate(
                channel=channel_name,
                socket_id=socket_id,
                custom_data={
                    'user_id': user_id,
                    'user_info': {
                        'name': request.user.get_full_name() or request.user.username,
                        'user_type': request.user.user_type
                    }
                }
            )
            return JsonResponse(auth)
        
        return JsonResponse({'error': 'Forbidden'}, status=403)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
    


@login_required
def api_ride_details(request):
    """AJAX endpoint for ride details"""
    ride_id = request.GET.get('ride_id')
    try:
        ride = Ride.objects.get(id=ride_id)
        # Check permission
        if request.user.user_type == 'customer' and ride.customer != request.user:
            return JsonResponse({'success': False, 'error': 'Permission denied'})
        if request.user.user_type == 'driver' and ride.driver != request.user:
            return JsonResponse({'success': False, 'error': 'Permission denied'})
        
        html = render_to_string('rides/ride_details.html', {'ride': ride})
        return JsonResponse({'success': True, 'html': html})
    except Ride.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Ride not found'})

@login_required
def api_generate_receipt(request):
    """Generate receipt PDF"""
    ride_id = request.GET.get('ride_id')
    format_type = request.GET.get('format', 'pdf')
    # Implement PDF generation logic
    pass

@login_required
def api_send_receipt_email(request):
    """Send receipt via email"""
    if request.method == 'POST':
        data = json.loads(request.body)
        ride_id = data.get('ride_id')
        # Implement email sending logic
        return JsonResponse({'success': True})
    


@login_required
def request_service(request):
    """Main service request page with vehicle type selection"""
    # Get available vehicle types grouped by category
    vehicle_types_by_category = VehicleService.get_available_vehicle_types()
    
    context = {
        'vehicle_types_by_category': vehicle_types_by_category,
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'PUSHER_KEY': settings.PUSHER_KEY,
        'PUSHER_CLUSTER': settings.PUSHER_CLUSTER,
    }
    
    return render(request, 'front_dashboard/rides/request_service.html', context)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_request_service(request):
    """API endpoint to request a service"""
    try:
        data = json.loads(request.body)
        user = request.user
        
        # Validate data
        required_fields = ['pickup_address', 'pickup_lat', 'pickup_lng', 
                          'destination_address', 'destination_lat', 'destination_lng',
                          'distance_km', 'eta_minutes', 'selected_vehicle_types']
        
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }, status=400)
        
        # Create service request
        service_request, notifications_sent = EnhancedRideService.create_service_request(
            user, data
        )
        
        return JsonResponse({
            'success': True,
            'request_id': str(service_request.id),
            'notifications_sent': len(notifications_sent),
            'fare_estimate': float(service_request.fare_estimate),
            'message': f'Service request sent to {len(notifications_sent)} providers'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_accept_service(request):
    """API endpoint for driver to accept a service request"""
    try:
        data = json.loads(request.body)
        request_id = data.get('request_id')
        
        # Get driver
        driver = get_object_or_404(User, id=request.user.id, user_type='driver')
        
        # Get service request
        service_request = get_object_or_404(ServiceRequest, id=request_id)
        
        # Check if request is still available
        if service_request.status != 'searching':
            return JsonResponse({
                'success': False,
                'error': 'Service request no longer available'
            }, status=400)
        
        # Get driver's available vehicle
        available_vehicle = Vehicle.objects.filter(
            owner=driver,
            is_available=True,
            current_status='available'
        ).first()
        
        if not available_vehicle:
            return JsonResponse({
                'success': False,
                'error': 'No available vehicle'
            }, status=400)
        
        # Update service request
        service_request.assigned_driver = driver
        service_request.assigned_vehicle = available_vehicle
        service_request.status = 'accepted'
        service_request.accepted_at = timezone.now()
        service_request.save()
        
        # Update vehicle status
        available_vehicle.current_status = 'on_ride'
        available_vehicle.is_available = False
        available_vehicle.save()
        
        # Cancel other requests
        EnhancedNotificationService.cancel_other_requests(request_id, driver.id)
        
        # Notify customer
        driver_profile = driver.profile
        
        notification_data = {
            'request_id': str(service_request.id),
            'driver_id': driver.id,
            'driver_name': driver.get_full_name() or driver.username,
            'driver_rating': float(driver_profile.average_rating) if driver_profile else 4.5,
            'vehicle_info': f"{available_vehicle.make} {available_vehicle.model} - {available_vehicle.license_plate}",
            'vehicle_type': available_vehicle.vehicle_type.name,
            'eta_minutes': 5,  # Calculate actual ETA
            'pickup_address': service_request.pickup_address,
            'fare': float(service_request.fare_estimate),
            'message': 'Service provider accepted your request!'
        }
        
        EnhancedNotificationService.send_to_customer(
            service_request.customer.id,
            'service_accepted',
            notification_data
        )
        
        return JsonResponse({
            'success': True,
            'request_id': str(service_request.id),
            'customer_name': service_request.customer.get_full_name(),
            'pickup_address': service_request.pickup_address,
            'dropoff_address': service_request.dropoff_address,
            'fare': float(service_request.fare_estimate),
            'message': 'Service request accepted successfully'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_reject_service(request):
    """API endpoint for driver to reject a service request"""
    try:
        data = json.loads(request.body)
        request_id = data.get('request_id')
        
        # Here you would update the request status
        # For now, just return success
        
        return JsonResponse({
            'success': True,
            'message': 'Service request rejected'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_update_vehicle_location(request):
    """API endpoint to update vehicle location"""
    try:
        data = json.loads(request.body)
        lat = data.get('lat')
        lng = data.get('lng')
        
        if not lat or not lng:
            return JsonResponse({
                'success': False,
                'error': 'Latitude and longitude required'
            }, status=400)
        
        # Get driver's vehicle
        vehicle = Vehicle.objects.filter(owner=request.user).first()
        
        if not vehicle:
            return JsonResponse({
                'success': False,
                'error': 'No vehicle found'
            }, status=400)
        
        # Update location
        success, message = VehicleService.update_vehicle_location(vehicle.id, lat, lng)
        
        if success:
            # If vehicle has active service, update customer
            active_service = ServiceRequest.objects.filter(
                assigned_vehicle=vehicle,
                status__in=['accepted', 'arrived', 'started', 'in_progress']
            ).first()
            
            if active_service:
                EnhancedNotificationService.send_to_customer(
                    active_service.customer.id,
                    'vehicle_location_update',
                    {
                        'request_id': str(active_service.id),
                        'vehicle_id': vehicle.id,
                        'lat': float(lat),
                        'lng': float(lng),
                        'timestamp': timezone.now().isoformat()
                    }
                )
            
            return JsonResponse({
                'success': True,
                'message': message,
                'lat': lat,
                'lng': lng
            })
        else:
            return JsonResponse({
                'success': False,
                'error': message
            }, status=400)
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
@login_required
def api_nearby_vehicles(request):
    """API endpoint to get nearby vehicles"""
    try:
        lat = float(request.GET.get('lat', 0))
        lng = float(request.GET.get('lng', 0))
        radius_km = float(request.GET.get('radius', 5))
        vehicle_category = request.GET.get('category')
        service_type = request.GET.get('service_type')
        
        if lat == 0 or lng == 0:
            return JsonResponse({
                'success': False,
                'error': 'Valid coordinates required'
            }, status=400)
        
        # Get nearby vehicles
        nearby_vehicles = EnhancedLocationService.get_nearby_vehicles(
            lat, lng, radius_km, vehicle_category, service_type
        )
        
        # Prepare response data
        vehicles_data = []
        for vehicle_data in nearby_vehicles[:20]:  # Limit to 20 vehicles
            vehicle = vehicle_data['vehicle']
            vehicle_type = vehicle.vehicle_type
            
            vehicles_data.append({
                'id': vehicle.id,
                'driver_id': vehicle.owner.id,
                'driver_name': vehicle.owner.get_full_name() or vehicle.owner.username,
                'vehicle_type': vehicle_type.name,
                'vehicle_category': vehicle_type.category,
                'vehicle_icon': vehicle_type.icon,
                'make': vehicle.make,
                'model': vehicle.model,
                'license_plate': vehicle.license_plate,
                'color': vehicle.color,
                'rating': float(vehicle.average_rating),
                'total_rides': vehicle.total_rides,
                'distance_km': round(vehicle_data['distance_km'], 2),
                'eta_minutes': round(vehicle_data['eta_minutes'], 0),
                'latitude': float(vehicle.current_latitude),
                'longitude': float(vehicle.current_longitude),
                'max_passengers': vehicle_type.max_passengers,
                'max_weight_kg': vehicle_type.max_weight_kg,
                'available': vehicle.is_available and vehicle.current_status == 'available'
            })
        
        # Group by category for frontend
        vehicles_by_category = {}
        for vehicle in vehicles_data:
            category = vehicle['vehicle_category']
            if category not in vehicles_by_category:
                vehicles_by_category[category] = []
            vehicles_by_category[category].append(vehicle)
        
        return JsonResponse({
            'success': True,
            'vehicles': vehicles_data,
            'vehicles_by_category': vehicles_by_category,
            'total_vehicles': len(vehicles_data),
            'timestamp': timezone.now().isoformat()
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
@login_required
def api_vehicle_types(request):
    """API endpoint to get available vehicle types"""
    try:
        service_type = request.GET.get('service_type')
        passenger_count = int(request.GET.get('passengers', 1))
        load_weight_kg = float(request.GET.get('load_weight', 0))
        
        vehicle_types = VehicleType.objects.filter(is_active=True)
        
        # Filter by service type if provided
        if service_type:
            suitable_categories = EnhancedLocationService.get_suitable_categories_for_service(service_type)
            vehicle_types = vehicle_types.filter(category__in=suitable_categories)
        
        # Filter by passenger capacity
        if passenger_count > 0:
            vehicle_types = vehicle_types.filter(max_passengers__gte=passenger_count)
        
        # Filter by load capacity
        if load_weight_kg > 0:
            vehicle_types = vehicle_types.filter(max_weight_kg__gte=load_weight_kg)
        
        # Prepare response
        vehicle_types_data = []
        for vt in vehicle_types:
            # Calculate sample fare for 5km, 15 minutes
            sample_fare = EnhancedRideService.calculate_fare(
                vt, 5, 15, 1.0, passenger_count, load_weight_kg, service_type
            )
            
            # Count available vehicles
            available_count = Vehicle.objects.filter(
                vehicle_type=vt,
                is_available=True,
                current_status='available'
            ).count()
            
            vehicle_types_data.append({
                'id': vt.id,
                'name': vt.name,
                'category': vt.category,
                'icon': vt.icon,
                'description': vt.description,
                'base_fare': float(vt.base_fare),
                'per_km_rate': float(vt.per_km_rate),
                'per_minute_rate': float(vt.per_minute_rate),
                'minimum_fare': float(vt.minimum_fare),
                'max_passengers': vt.max_passengers,
                'max_weight_kg': vt.max_weight_kg,
                'sample_fare': sample_fare,
                'available_count': available_count,
                'estimated_wait_time': VehicleService.calculate_wait_time(vt.category)
            })
        
        return JsonResponse({
            'success': True,
            'vehicle_types': vehicle_types_data,
            'count': len(vehicle_types_data)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@login_required
def driver_dashboard(request):
    """Driver dashboard with vehicle management"""
    driver = get_object_or_404(User, id=request.user.id, user_type='driver')
    
    # Get driver's vehicles
    vehicles = Vehicle.objects.filter(owner=driver).select_related('vehicle_type')
    
    # Get active service
    active_service = ServiceRequest.objects.filter(
        assigned_driver=driver,
        status__in=['accepted', 'arrived', 'started', 'in_progress']
    ).first()
    
    # Get driver preferences
    try:
        preferences = DriverServicePreference.objects.get(driver=driver)
    except DriverServicePreference.DoesNotExist:
        preferences = None
    
    # Get available vehicle types for preferences
    all_vehicle_types = VehicleType.objects.filter(is_active=True)
    
    context = {
        'driver': driver,
        'vehicles': vehicles,
        'active_service': active_service,
        'preferences': preferences,
        'all_vehicle_types': all_vehicle_types,
        'PUSHER_KEY': settings.PUSHER_KEY,
        'PUSHER_CLUSTER': settings.PUSHER_CLUSTER,
    }
    
    return render(request, 'rides/driver_dashboard.html', context)