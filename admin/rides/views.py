from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.conf import settings
import json
import pusher
import uuid
from datetime import datetime, timedelta

from userauth.models import User, Profile
from .models import (
    VehicleType, Vehicle, ServiceRequest, RideRequest,
    DriverServicePreference, RideTracking, Rating, Payment
)
from .services import (
    EnhancedLocationService, EnhancedRideService,
    EnhancedNotificationService, VehicleService
)

# ============================
# SERVICE REQUEST PAGES
# ============================

@login_required
def request_service(request):
    """Main service request page"""
    vehicle_types_by_category = VehicleService.get_available_vehicle_types()
    
    context = {
        'vehicle_types_by_category': vehicle_types_by_category,
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'PUSHER_KEY': settings.PUSHER_KEY,
        'PUSHER_CLUSTER': settings.PUSHER_CLUSTER,
        'user': request.user,
    }
    
    return render(request, 'front_dashboard/rides/request_service.html', context)

@login_required
def request_ride(request):
    """Specific ride hailing request page"""
    vehicle_types = VehicleType.objects.filter(
        category__in=['bike', 'car', 'auto', 'luxury'],
        is_active=True
    )
    
    context = {
        'vehicle_types': vehicle_types,
        'service_type': 'ride_hailing',
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'user': request.user,
    }
    
    return render(request, 'front_dashboard/rides/request_ride.html', context)

@login_required
def request_transport(request):
    """Goods transport request page"""
    vehicle_types = VehicleType.objects.filter(
        category__in=['van', 'loader', 'truck'],
        is_active=True
    )
    
    context = {
        'vehicle_types': vehicle_types,
        'service_type': 'goods_transport',
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'user': request.user,
    }
    
    return render(request, 'rides/request_transport.html', context)

@login_required
def request_delivery(request):
    """Package delivery request page"""
    vehicle_types = VehicleType.objects.filter(
        category__in=['bike', 'car', 'auto'],
        is_active=True
    )
    
    context = {
        'vehicle_types': vehicle_types,
        'service_type': 'package_delivery',
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'user': request.user,
    }
    
    return render(request, 'rides/request_delivery.html', context)

@login_required
def request_rental(request):
    """Vehicle rental request page"""
    vehicle_types = VehicleType.objects.filter(
        category__in=['car', 'bike', 'luxury'],
        is_active=True
    )
    
    context = {
        'vehicle_types': vehicle_types,
        'service_type': 'vehicle_rental',
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'user': request.user,
    }
    
    return render(request, 'rides/request_rental.html', context)

# ============================
# DRIVER PAGES
# ============================

@login_required
def driver_dashboard(request):
    """Driver main dashboard"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    driver = request.user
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
    
    # Get today's stats
    today = timezone.now().date()
    today_services = ServiceRequest.objects.filter(
        assigned_driver=driver,
        status='completed',
        completed_at__date=today
    )
    
    today_earnings = sum([s.fare_estimate for s in today_services])
    
    context = {
        'driver': driver,
        'vehicles': vehicles,
        'active_service': active_service,
        'preferences': preferences,
        'all_vehicle_types': all_vehicle_types,
        'today_earnings': today_earnings,
        'today_rides': today_services.count(),
        'PUSHER_KEY': settings.PUSHER_KEY,
        'PUSHER_CLUSTER': settings.PUSHER_CLUSTER,
    }
    
    return render(request, 'rides/driver_dashboard.html', context)

@login_required
def driver_online(request):
    """Driver go online page"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    # Update driver status
    driver = request.user
    vehicles = Vehicle.objects.filter(owner=driver)
    
    for vehicle in vehicles:
        vehicle.is_available = True
        vehicle.current_status = 'available'
        vehicle.save()
    
    # Update driver location status if exists
    from .models import DriverLocation
    try:
        driver_location = DriverLocation.objects.get(driver=driver)
        driver_location.is_online = True
        driver_location.save()
    except DriverLocation.DoesNotExist:
        pass
    
    return redirect('rides:driver_dashboard')

@login_required
def driver_offline(request):
    """Driver go offline page"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    # Update driver status
    driver = request.user
    vehicles = Vehicle.objects.filter(owner=driver)
    
    for vehicle in vehicles:
        vehicle.is_available = False
        vehicle.current_status = 'offline'
        vehicle.save()
    
    # Update driver location status if exists
    from .models import DriverLocation
    try:
        driver_location = DriverLocation.objects.get(driver=driver)
        driver_location.is_online = False
        driver_location.save()
    except DriverLocation.DoesNotExist:
        pass
    
    return redirect('rides:driver_dashboard')

@login_required
def driver_rides(request):
    """Driver ride history"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    driver = request.user
    rides = ServiceRequest.objects.filter(assigned_driver=driver).order_by('-requested_at')
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        rides = rides.filter(status=status_filter)
    
    # Filter by date
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if date_from:
        rides = rides.filter(requested_at__date__gte=date_from)
    if date_to:
        rides = rides.filter(requested_at__date__lte=date_to)
    
    context = {
        'rides': rides,
        'driver': driver,
        'status_choices': ServiceRequest.STATUS_CHOICES,
    }
    
    return render(request, 'rides/driver_rides.html', context)

@login_required
def driver_earnings(request):
    """Driver earnings report"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    driver = request.user
    
    # Filter by date range
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    completed_rides = ServiceRequest.objects.filter(
        assigned_driver=driver,
        status='completed'
    )
    
    if date_from:
        completed_rides = completed_rides.filter(completed_at__date__gte=date_from)
    if date_to:
        completed_rides = completed_rides.filter(completed_at__date__lte=date_to)
    
    # Calculate totals
    total_earnings = sum([ride.fare_estimate for ride in completed_rides])
    total_rides = completed_rides.count()
    
    # Group by day for chart
    daily_earnings = {}
    for ride in completed_rides:
        day = ride.completed_at.date()
        if day not in daily_earnings:
            daily_earnings[day] = 0
        daily_earnings[day] += float(ride.fare_estimate)
    
    context = {
        'driver': driver,
        'rides': completed_rides.order_by('-completed_at'),
        'total_earnings': total_earnings,
        'total_rides': total_rides,
        'daily_earnings': daily_earnings,
        'date_from': date_from,
        'date_to': date_to,
    }
    
    return render(request, 'rides/driver_earnings.html', context)

@login_required
def driver_rating(request):
    """Driver ratings and reviews"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    driver = request.user
    ratings = Rating.objects.filter(ride__assigned_driver=driver).select_related('ride')
    
    # Calculate average
    if ratings:
        avg_rating = sum([r.driver_rating for r in ratings if r.driver_rating]) / len([r for r in ratings if r.driver_rating])
    else:
        avg_rating = 0
    
    context = {
        'driver': driver,
        'ratings': ratings,
        'avg_rating': avg_rating,
        'total_ratings': ratings.count(),
    }
    
    return render(request, 'rides/driver_rating.html', context)

# ============================
# VEHICLE MANAGEMENT
# ============================

@login_required
def vehicle_list(request):
    """List driver's vehicles"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    driver = request.user
    vehicles = Vehicle.objects.filter(owner=driver).select_related('vehicle_type')
    
    context = {
        'vehicles': vehicles,
        'driver': driver,
    }
    
    return render(request, 'rides/vehicle_list.html', context)

@login_required
def add_vehicle(request):
    """Add new vehicle"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    if request.method == 'POST':
        # Process form data
        make = request.POST.get('make')
        model = request.POST.get('model')
        year = request.POST.get('year')
        color = request.POST.get('color')
        license_plate = request.POST.get('license_plate')
        vehicle_type_id = request.POST.get('vehicle_type')
        
        try:
            vehicle_type = VehicleType.objects.get(id=vehicle_type_id)
            
            vehicle = Vehicle.objects.create(
                owner=request.user,
                vehicle_type=vehicle_type,
                make=make,
                model=model,
                year=year,
                color=color,
                license_plate=license_plate,
                is_active=True,
                is_available=True,
                current_status='available'
            )
            
            return redirect('rides:vehicle_list')
        except Exception as e:
            error = str(e)
    else:
        error = None
    
    vehicle_types = VehicleType.objects.filter(is_active=True)
    
    context = {
        'vehicle_types': vehicle_types,
        'error': error,
    }
    
    return render(request, 'rides/add_vehicle.html', context)

@login_required
def vehicle_detail(request, vehicle_id):
    """Vehicle details"""
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.user)
    
    # Get vehicle's ride history
    rides = ServiceRequest.objects.filter(assigned_vehicle=vehicle).order_by('-requested_at')
    
    context = {
        'vehicle': vehicle,
        'rides': rides,
    }
    
    return render(request, 'rides/vehicle_detail.html', context)

@login_required
def edit_vehicle(request, vehicle_id):
    """Edit vehicle"""
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.user)
    
    if request.method == 'POST':
        vehicle.make = request.POST.get('make', vehicle.make)
        vehicle.model = request.POST.get('model', vehicle.model)
        vehicle.year = request.POST.get('year', vehicle.year)
        vehicle.color = request.POST.get('color', vehicle.color)
        vehicle.license_plate = request.POST.get('license_plate', vehicle.license_plate)
        
        vehicle_type_id = request.POST.get('vehicle_type')
        if vehicle_type_id:
            try:
                vehicle.vehicle_type = VehicleType.objects.get(id=vehicle_type_id)
            except VehicleType.DoesNotExist:
                pass
        
        vehicle.save()
        return redirect('rides:vehicle_detail', vehicle_id=vehicle.id)
    
    vehicle_types = VehicleType.objects.filter(is_active=True)
    
    context = {
        'vehicle': vehicle,
        'vehicle_types': vehicle_types,
    }
    
    return render(request, 'rides/edit_vehicle.html', context)

@login_required
def delete_vehicle(request, vehicle_id):
    """Delete vehicle"""
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.user)
    
    if request.method == 'POST':
        vehicle.delete()
        return redirect('rides:vehicle_list')
    
    context = {
        'vehicle': vehicle,
    }
    
    return render(request, 'rides/delete_vehicle.html', context)

@login_required
def update_vehicle_status(request, vehicle_id):
    """Update vehicle status"""
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.user)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        
        if status in ['available', 'on_ride', 'maintenance', 'offline']:
            vehicle.current_status = status
            vehicle.is_available = (status == 'available')
            vehicle.save()
        
        return redirect('rides:vehicle_detail', vehicle_id=vehicle.id)
    
    return redirect('rides:vehicle_detail', vehicle_id=vehicle.id)

# ============================
# SERVICE PREFERENCES
# ============================

@login_required
def driver_preferences(request):
    """Driver service preferences"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    driver = request.user
    
    try:
        preferences = DriverServicePreference.objects.get(driver=driver)
    except DriverServicePreference.DoesNotExist:
        preferences = None
    
    vehicle_types = VehicleType.objects.filter(is_active=True)
    
    context = {
        'preferences': preferences,
        'vehicle_types': vehicle_types,
        'driver': driver,
    }
    
    return render(request, 'rides/driver_preferences.html', context)

@login_required
def edit_preferences(request):
    """Edit driver preferences"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    driver = request.user
    
    if request.method == 'POST':
        try:
            preferences, created = DriverServicePreference.objects.get_or_create(driver=driver)
            
            # Update vehicle types
            vehicle_type_ids = request.POST.getlist('vehicle_types')
            preferences.vehicle_types.set(vehicle_type_ids)
            
            # Update other fields
            preferences.service_radius_km = request.POST.get('service_radius_km', 10)
            preferences.is_24_hours = request.POST.get('is_24_hours') == 'on'
            
            start_time = request.POST.get('start_time')
            end_time = request.POST.get('end_time')
            
            if start_time:
                preferences.start_time = start_time
            if end_time:
                preferences.end_time = end_time
            
            preferences.accepts_surge_pricing = request.POST.get('accepts_surge_pricing') == 'on'
            preferences.save()
            
            return redirect('rides:driver_preferences')
        except Exception as e:
            error = str(e)
    else:
        error = None
    
    vehicle_types = VehicleType.objects.filter(is_active=True)
    
    context = {
        'vehicle_types': vehicle_types,
        'error': error,
        'driver': driver,
    }
    
    return render(request, 'rides/edit_preferences.html', context)

# ============================
# RIDE MANAGEMENT
# ============================

@login_required
def ride_detail(request, ride_id):
    """Ride details"""
    try:
        ride = ServiceRequest.objects.get(id=ride_id)
        
        # Check if user has permission to view
        if request.user != ride.customer and request.user != ride.assigned_driver and not request.user.is_staff:
            return redirect('dashboard:dashboard')
        
        # Get tracking info if exists
        try:
            tracking = RideTracking.objects.get(ride=ride)
        except RideTracking.DoesNotExist:
            tracking = None
        
        # Get rating if exists
        try:
            rating = Rating.objects.get(ride=ride)
        except Rating.DoesNotExist:
            rating = None
        
        context = {
            'ride': ride,
            'tracking': tracking,
            'rating': rating,
        }
        
        return render(request, 'rides/ride_detail.html', context)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

@login_required
def track_ride(request, ride_id):
    """Track ride on map"""
    try:
        ride = ServiceRequest.objects.get(id=ride_id)
        
        # Check if user has permission to view
        if request.user != ride.customer and request.user != ride.assigned_driver and not request.user.is_staff:
            return redirect('dashboard:dashboard')
        
        # Get tracking info
        try:
            tracking = RideTracking.objects.get(ride=ride)
        except RideTracking.DoesNotExist:
            tracking = None
        
        context = {
            'ride': ride,
            'tracking': tracking,
            'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        }
        
        return render(request, 'rides/track_ride.html', context)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

@login_required
def cancel_ride(request, ride_id):
    """Cancel ride"""
    try:
        ride = ServiceRequest.objects.get(id=ride_id)
        
        # Check if user has permission to cancel
        if request.user != ride.customer and request.user != ride.assigned_driver and not request.user.is_staff:
            return redirect('dashboard:dashboard')
        
        if request.method == 'POST':
            reason = request.POST.get('reason', '')
            
            ride.status = 'cancelled'
            ride.cancelled_at = timezone.now()
            ride.cancellation_reason = reason
            ride.save()
            
            # Notify other party
            if request.user == ride.customer:
                # Notify driver
                if ride.assigned_driver:
                    EnhancedNotificationService.send_to_driver(
                        ride.assigned_driver.id,
                        'ride_cancelled',
                        {
                            'ride_id': str(ride.id),
                            'message': 'Customer cancelled the ride',
                            'reason': reason
                        }
                    )
            else:
                # Notify customer
                EnhancedNotificationService.send_to_customer(
                    ride.customer.id,
                    'ride_cancelled',
                    {
                        'ride_id': str(ride.id),
                        'message': 'Driver cancelled the ride',
                        'reason': reason
                    }
                )
            
            return redirect('dashboard:dashboard')
        
        context = {
            'ride': ride,
        }
        
        return render(request, 'rides/cancel_ride.html', context)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

@login_required
def rate_ride(request, ride_id):
    """Rate ride after completion"""
    try:
        ride = ServiceRequest.objects.get(id=ride_id)
        
        # Check if user has permission to rate
        if request.user != ride.customer and request.user != ride.assigned_driver:
            return redirect('dashboard:dashboard')
        
        # Check if ride is completed
        if ride.status != 'completed':
            return redirect('dashboard:dashboard')
        
        # Check if already rated
        try:
            rating = Rating.objects.get(ride=ride)
        except Rating.DoesNotExist:
            rating = None
        
        if request.method == 'POST':
            rating_value = request.POST.get('rating')
            comment = request.POST.get('comment', '')
            
            if rating is None:
                rating = Rating.objects.create(ride=ride)
            
            if request.user == ride.customer:
                rating.customer_rating = rating_value
                rating.customer_comment = comment
            else:
                rating.driver_rating = rating_value
                rating.driver_comment = comment
            
            rating.save()
            
            return redirect('rides:ride_detail', ride_id=ride.id)
        
        context = {
            'ride': ride,
            'rating': rating,
        }
        
        return render(request, 'rides/rate_ride.html', context)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

# ============================
# SERVICE DETAILS
# ============================

@login_required
def service_detail(request, service_id):
    """Service details"""
    try:
        service = ServiceRequest.objects.get(id=service_id)
        
        # Check if user has permission to view
        if request.user != service.customer and request.user != service.assigned_driver and not request.user.is_staff:
            return redirect('dashboard:dashboard')
        
        context = {
            'service': service,
        }
        
        return render(request, 'rides/service_detail.html', context)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

@login_required
def update_service_status(request, service_id):
    """Update service status (for drivers)"""
    try:
        service = ServiceRequest.objects.get(id=service_id, assigned_driver=request.user)
        
        if request.method == 'POST':
            status = request.POST.get('status')
            
            if status in ['arrived', 'started', 'in_progress', 'completed']:
                old_status = service.status
                service.status = status
                
                # Set timestamps
                if status == 'arrived' and not service.arrived_at:
                    service.arrived_at = timezone.now()
                elif status == 'started' and not service.started_at:
                    service.started_at = timezone.now()
                elif status == 'completed' and not service.completed_at:
                    service.completed_at = timezone.now()
                
                service.save()
                
                # Notify customer
                EnhancedNotificationService.send_to_customer(
                    service.customer.id,
                    'service_status_update',
                    {
                        'service_id': str(service.id),
                        'old_status': old_status,
                        'new_status': status,
                        'message': f'Service status updated to {status}'
                    }
                )
        
        return redirect('rides:service_detail', service_id=service.id)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

# ============================
# MAP VIEWS
# ============================

@login_required
def map_view(request):
    """Interactive map view"""
    context = {
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'user': request.user,
    }
    
    return render(request, 'rides/map_view.html', context)

@login_required
def map_drivers_view(request):
    """Map view showing nearby drivers"""
    context = {
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'user': request.user,
    }
    
    return render(request, 'rides/map_drivers.html', context)

@login_required
def map_vehicles_view(request):
    """Map view showing nearby vehicles"""
    context = {
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'user': request.user,
    }
    
    return render(request, 'rides/map_vehicles.html', context)

# ============================
# PAYMENT PAGES
# ============================

@login_required
def payment_page(request, ride_id):
    """Payment page for a ride"""
    try:
        ride = ServiceRequest.objects.get(id=ride_id, customer=request.user)
        
        # Check if payment already exists
        try:
            payment = Payment.objects.get(ride=ride)
        except Payment.DoesNotExist:
            payment = None
        
        context = {
            'ride': ride,
            'payment': payment,
        }
        
        return render(request, 'rides/payment_page.html', context)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

@login_required
def process_payment(request, ride_id):
    """Process payment for a ride"""
    try:
        ride = ServiceRequest.objects.get(id=ride_id, customer=request.user)
        
        if request.method == 'POST':
            payment_method = request.POST.get('payment_method', 'cash')
            
            # Create payment record
            payment = Payment.objects.create(
                ride=ride,
                payment_id=f"PAY_{uuid.uuid4().hex[:16]}",
                payment_method=payment_method,
                amount=ride.fare_estimate,
                status='pending'
            )
            
            # Process payment based on method
            if payment_method == 'cash':
                payment.status = 'completed'
                payment.save()
                
                # Update ride status
                ride.status = 'completed'
                ride.completed_at = timezone.now()
                ride.save()
                
                return redirect('rides:payment_success')
            else:
                # For online payments, redirect to payment gateway
                # This is a simplified version
                payment.transaction_data = {
                    'redirect_url': '/payment/gateway/',
                    'timestamp': timezone.now().isoformat()
                }
                payment.save()
                
                # In real app, redirect to payment gateway
                return redirect('rides:payment_success')
        
        return redirect('rides:payment_page', ride_id=ride.id)
        
    except ServiceRequest.DoesNotExist:
        return redirect('dashboard:dashboard')

@login_required
def payment_success(request):
    """Payment success page"""
    return render(request, 'rides/payment_success.html')

@login_required
def payment_failed(request):
    """Payment failed page"""
    return render(request, 'rides/payment_failed.html')

# ============================
# SUPPORT PAGES
# ============================

@login_required
def support(request):
    """Support center"""
    return render(request, 'rides/support.html')

@login_required
def contact_support(request):
    """Contact support"""
    if request.method == 'POST':
        name = request.POST.get('name', request.user.get_full_name())
        email = request.POST.get('email', request.user.email)
        subject = request.POST.get('subject', '')
        message = request.POST.get('message', '')
        
        # Here you would save the support ticket to database
        # For now, just show success message
        
        context = {
            'success': True,
            'message': 'Your message has been sent to support team.'
        }
        
        return render(request, 'rides/contact_support.html', context)
    
    return render(request, 'rides/contact_support.html')

@login_required
def faq(request):
    """FAQ page"""
    faqs = [
        {
            'question': 'How do I request a ride?',
            'answer': 'Go to the Request Service page, select your pickup and destination locations, choose vehicle type, and confirm.'
        },
        {
            'question': 'How is fare calculated?',
            'answer': 'Fare is calculated based on distance, time, vehicle type, and demand.'
        },
        {
            'question': 'How do I become a driver?',
            'answer': 'Register as a driver, complete verification, add your vehicle details, and start accepting rides.'
        },
        {
            'question': 'What payment methods are accepted?',
            'answer': 'We accept cash, credit/debit cards, and digital wallets.'
        },
        {
            'question': 'How do I cancel a ride?',
            'answer': 'Go to your active ride and click the cancel button. Note that cancellation fees may apply.'
        },
    ]
    
    context = {
        'faqs': faqs,
    }
    
    return render(request, 'rides/faq.html', context)

# ============================
# PUSHER AUTHENTICATION
# ============================

@csrf_exempt
def pusher_auth(request):
    """Authenticate users for private Pusher channels"""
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
        
        if channel_name.startswith('private-driver-'):
            # Check if user is a driver
            if request.user.user_type == 'driver':
                auth = pusher_client.authenticate(
                    channel=channel_name,
                    socket_id=socket_id,
                    custom_data={
                        'user_id': user_id,
                        'user_info': {
                            'name': request.user.get_full_name(),
                            'role': 'driver'
                        }
                    }
                )
                return JsonResponse(auth)
        
        elif channel_name.startswith('private-customer-'):
            # Check if user is a customer
            if request.user.user_type == 'customer':
                auth = pusher_client.authenticate(
                    channel=channel_name,
                    socket_id=socket_id,
                    custom_data={
                        'user_id': user_id,
                        'user_info': {
                            'name': request.user.get_full_name(),
                            'role': 'customer'
                        }
                    }
                )
                return JsonResponse(auth)
        
        return JsonResponse({'error': 'Forbidden'}, status=403)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# ============================
# API ENDPOINTS
# ============================

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_request_service(request):
    """API endpoint to request a service"""
    try:
        data = json.loads(request.body)
        user = request.user
        
        # Validate data
        required_fields = [
            'pickup_address', 'pickup_lat', 'pickup_lng',
            'destination_address', 'destination_lat', 'destination_lng',
            'distance_km', 'eta_minutes',
            ]
        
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
        
        if not request_id:
            return JsonResponse({
                'success': False,
                'error': 'Request ID required'
            }, status=400)
        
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
        
        if not request_id:
            return JsonResponse({
                'success': False,
                'error': 'Request ID required'
            }, status=400)
        
        # For now, just return success
        # In a real implementation, you would update the RideRequest status
        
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
        vehicle.current_latitude = lat
        vehicle.current_longitude = lng
        vehicle.last_location_update = timezone.now()
        vehicle.save()
        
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
            'message': 'Location updated',
            'lat': lat,
            'lng': lng
        })
        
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
        
        return JsonResponse({
            'success': True,
            'vehicles': vehicles_data,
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

@csrf_exempt
@require_http_methods(["GET"])
@login_required
def api_ride_status(request):
    """API endpoint to get ride status"""
    try:
        ride_id = request.GET.get('ride_id')
        
        if not ride_id:
            return JsonResponse({
                'success': False,
                'error': 'Ride ID required'
            }, status=400)
        
        ride = get_object_or_404(ServiceRequest, id=ride_id)
        
        # Check if user has permission
        if request.user != ride.customer and request.user != ride.assigned_driver:
            return JsonResponse({
                'success': False,
                'error': 'Unauthorized'
            }, status=403)
        
        return JsonResponse({
            'success': True,
            'ride_id': str(ride.id),
            'status': ride.status,
            'driver_name': ride.assigned_driver.get_full_name() if ride.assigned_driver else None,
            'vehicle_info': f"{ride.assigned_vehicle.make} {ride.assigned_vehicle.model}" if ride.assigned_vehicle else None,
            'pickup_address': ride.pickup_address,
            'dropoff_address': ride.dropoff_address,
            'fare': float(ride.fare_estimate) if ride.fare_estimate else 0,
            'created_at': ride.requested_at.isoformat() if ride.requested_at else None,
            'accepted_at': ride.accepted_at.isoformat() if ride.accepted_at else None,
            'started_at': ride.started_at.isoformat() if ride.started_at else None,
            'completed_at': ride.completed_at.isoformat() if ride.completed_at else None,
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_calculate_fare(request):
    """API endpoint to calculate fare"""
    try:
        data = json.loads(request.body)
        
        vehicle_type_id = data.get('vehicle_type_id')
        distance_km = float(data.get('distance_km', 0))
        duration_minutes = int(data.get('duration_minutes', 0))
        passenger_count = int(data.get('passenger_count', 1))
        load_weight_kg = float(data.get('load_weight_kg', 0))
        service_type = data.get('service_type', 'ride_hailing')
        
        if not vehicle_type_id:
            return JsonResponse({
                'success': False,
                'error': 'Vehicle type ID required'
            }, status=400)
        
        vehicle_type = get_object_or_404(VehicleType, id=vehicle_type_id)
        
        # Calculate fare
        fare = EnhancedRideService.calculate_fare(
            vehicle_type,
            distance_km,
            duration_minutes,
            1.0,  # surge multiplier
            passenger_count,
            load_weight_kg,
            service_type
        )
        
        return JsonResponse({
            'success': True,
            'fare': fare,
            'vehicle_type': vehicle_type.name,
            'distance_km': distance_km,
            'duration_minutes': duration_minutes,
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def api_get_directions(request):
    """API endpoint to get directions"""
    try:
        origin_lat = request.GET.get('origin_lat')
        origin_lng = request.GET.get('origin_lng')
        dest_lat = request.GET.get('dest_lat')
        dest_lng = request.GET.get('dest_lng')
        
        if not all([origin_lat, origin_lng, dest_lat, dest_lng]):
            return JsonResponse({
                'success': False,
                'error': 'All coordinates required'
            }, status=400)
        
        directions = EnhancedLocationService.get_directions(
            float(origin_lat), float(origin_lng),
            float(dest_lat), float(dest_lng)
        )
        
        if directions:
            return JsonResponse({
                'success': True,
                'directions': directions
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Could not get directions'
            })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_cancel_ride(request):
    """API endpoint to cancel a ride"""
    try:
        data = json.loads(request.body)
        ride_id = data.get('ride_id')
        reason = data.get('reason', '')
        
        if not ride_id:
            return JsonResponse({
                'success': False,
                'error': 'Ride ID required'
            }, status=400)
        
        ride = get_object_or_404(ServiceRequest, id=ride_id)
        
        # Check if user has permission
        if request.user != ride.customer and request.user != ride.assigned_driver:
            return JsonResponse({
                'success': False,
                'error': 'Unauthorized'
            }, status=403)
        
        # Update ride status
        ride.status = 'cancelled'
        ride.cancelled_at = timezone.now()
        ride.cancellation_reason = reason
        ride.save()
        
        # Notify other party
        if request.user == ride.customer:
            # Notify driver
            if ride.assigned_driver:
                EnhancedNotificationService.send_to_driver(
                    ride.assigned_driver.id,
                    'ride_cancelled',
                    {
                        'ride_id': str(ride.id),
                        'message': 'Customer cancelled the ride',
                        'reason': reason
                    }
                )
        else:
            # Notify customer
            EnhancedNotificationService.send_to_customer(
                ride.customer.id,
                'ride_cancelled',
                {
                    'ride_id': str(ride.id),
                    'message': 'Driver cancelled the ride',
                    'reason': reason
                }
            )
        
        return JsonResponse({
            'success': True,
            'message': 'Ride cancelled successfully'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_start_ride(request):
    """API endpoint to start a ride"""
    try:
        data = json.loads(request.body)
        ride_id = data.get('ride_id')
        
        if not ride_id:
            return JsonResponse({
                'success': False,
                'error': 'Ride ID required'
            }, status=400)
        
        ride = get_object_or_404(ServiceRequest, id=ride_id, assigned_driver=request.user)
        
        # Update ride status
        ride.status = 'started'
        ride.started_at = timezone.now()
        ride.save()
        
        # Notify customer
        EnhancedNotificationService.send_to_customer(
            ride.customer.id,
            'ride_started',
            {
                'ride_id': str(ride.id),
                'message': 'Ride has started',
                'started_at': ride.started_at.isoformat()
            }
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Ride started successfully'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_complete_ride(request):
    """API endpoint to complete a ride"""
    try:
        data = json.loads(request.body)
        ride_id = data.get('ride_id')
        
        if not ride_id:
            return JsonResponse({
                'success': False,
                'error': 'Ride ID required'
            }, status=400)
        
        ride = get_object_or_404(ServiceRequest, id=ride_id, assigned_driver=request.user)
        
        # Update ride status
        ride.status = 'completed'
        ride.completed_at = timezone.now()
        ride.save()
        
        # Update vehicle status
        if ride.assigned_vehicle:
            ride.assigned_vehicle.current_status = 'available'
            ride.assigned_vehicle.is_available = True
            ride.assigned_vehicle.save()
        
        # Notify customer
        EnhancedNotificationService.send_to_customer(
            ride.customer.id,
            'ride_completed',
            {
                'ride_id': str(ride.id),
                'message': 'Ride has been completed',
                'completed_at': ride.completed_at.isoformat(),
                'fare': float(ride.fare_estimate) if ride.fare_estimate else 0
            }
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Ride completed successfully'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_rate_ride(request):
    """API endpoint to rate a ride"""
    try:
        data = json.loads(request.body)
        ride_id = data.get('ride_id')
        rating_value = data.get('rating')
        comment = data.get('comment', '')
        
        if not ride_id or not rating_value:
            return JsonResponse({
                'success': False,
                'error': 'Ride ID and rating required'
            }, status=400)
        
        ride = get_object_or_404(ServiceRequest, id=ride_id)
        
        # Check if user has permission
        if request.user != ride.customer and request.user != ride.assigned_driver:
            return JsonResponse({
                'success': False,
                'error': 'Unauthorized'
            }, status=403)
        
        # Check if ride is completed
        if ride.status != 'completed':
            return JsonResponse({
                'success': False,
                'error': 'Ride must be completed to rate'
            }, status=400)
        
        # Get or create rating
        rating, created = Rating.objects.get_or_create(ride=ride)
        
        # Update rating based on user type
        if request.user == ride.customer:
            rating.customer_rating = rating_value
            rating.customer_comment = comment
        else:
            rating.driver_rating = rating_value
            rating.driver_comment = comment
        
        rating.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Rating submitted successfully'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
@login_required
def api_driver_stats(request):
    """API endpoint to get driver statistics"""
    if request.user.user_type != 'driver':
        return JsonResponse({
            'success': False,
            'error': 'Only drivers can access this endpoint'
        }, status=403)
    
    try:
        driver = request.user
        
        # Calculate stats
        total_rides = ServiceRequest.objects.filter(assigned_driver=driver, status='completed').count()
        total_earnings = sum([
            ride.fare_estimate for ride in 
            ServiceRequest.objects.filter(assigned_driver=driver, status='completed')
            if ride.fare_estimate
        ])
        
        # Today's stats
        today = timezone.now().date()
        today_rides = ServiceRequest.objects.filter(
            assigned_driver=driver,
            status='completed',
            completed_at__date=today
        ).count()
        
        today_earnings = sum([
            ride.fare_estimate for ride in 
            ServiceRequest.objects.filter(
                assigned_driver=driver,
                status='completed',
                completed_at__date=today
            )
            if ride.fare_estimate
        ])
        
        # Weekly stats
        week_ago = today - timedelta(days=7)
        weekly_rides = ServiceRequest.objects.filter(
            assigned_driver=driver,
            status='completed',
            completed_at__date__gte=week_ago
        ).count()
        
        weekly_earnings = sum([
            ride.fare_estimate for ride in 
            ServiceRequest.objects.filter(
                assigned_driver=driver,
                status='completed',
                completed_at__date__gte=week_ago
            )
            if ride.fare_estimate
        ])
        
        # Get average rating
        ratings = Rating.objects.filter(ride__assigned_driver=driver, driver_rating__isnull=False)
        if ratings:
            avg_rating = sum([r.driver_rating for r in ratings]) / len(ratings)
        else:
            avg_rating = 0
        
        return JsonResponse({
            'success': True,
            'stats': {
                'total_rides': total_rides,
                'total_earnings': total_earnings,
                'today_rides': today_rides,
                'today_earnings': today_earnings,
                'weekly_rides': weekly_rides,
                'weekly_earnings': weekly_earnings,
                'average_rating': avg_rating,
                'total_ratings': ratings.count(),
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def api_search_location(request):
    """API endpoint to search for locations"""
    try:
        query = request.GET.get('q', '')
        
        if not query:
            return JsonResponse({
                'success': False,
                'error': 'Search query required'
            }, status=400)
        
        # This is a simplified version
        # In real app, you would use Google Places API or similar
        locations = []
        
        # Add some dummy locations for testing
        if 'delhi' in query.lower():
            locations = [
                {'name': 'Connaught Place, New Delhi', 'lat': 28.6315, 'lng': 77.2167},
                {'name': 'India Gate, New Delhi', 'lat': 28.6129, 'lng': 77.2295},
                {'name': 'Red Fort, Delhi', 'lat': 28.6562, 'lng': 77.2410},
            ]
        elif 'mumbai' in query.lower():
            locations = [
                {'name': 'Gateway of India, Mumbai', 'lat': 18.9220, 'lng': 72.8347},
                {'name': 'Marine Drive, Mumbai', 'lat': 18.9440, 'lng': 72.8235},
            ]
        
        return JsonResponse({
            'success': True,
            'locations': locations,
            'query': query
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def api_geocode(request):
    """API endpoint to geocode an address"""
    try:
        address = request.GET.get('address', '')
        
        if not address:
            return JsonResponse({
                'success': False,
                'error': 'Address required'
            }, status=400)
        
        # Use location service to geocode
        lat, lng = EnhancedLocationService.get_coordinates_from_address(address)
        
        if lat and lng:
            return JsonResponse({
                'success': True,
                'latitude': lat,
                'longitude': lng,
                'address': address
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Could not geocode address'
            })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def api_reverse_geocode(request):
    """API endpoint to reverse geocode coordinates"""
    try:
        lat = request.GET.get('lat')
        lng = request.GET.get('lng')
        
        if not lat or not lng:
            return JsonResponse({
                'success': False,
                'error': 'Coordinates required'
            }, status=400)
        
        # Use location service to reverse geocode
        address = EnhancedLocationService.get_address_from_coordinates(lat, lng)
        
        if address:
            return JsonResponse({
                'success': True,
                'address': address,
                'latitude': lat,
                'longitude': lng
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Could not reverse geocode coordinates'
            })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

# ============================
# ADDITIONAL API ENDPOINTS
# ============================

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_go_online(request):
    """API endpoint for driver to go online"""
    if request.user.user_type != 'driver':
        return JsonResponse({
            'success': False,
            'error': 'Only drivers can go online'
        }, status=403)
    
    try:
        driver = request.user
        vehicles = Vehicle.objects.filter(owner=driver)
        
        for vehicle in vehicles:
            vehicle.is_available = True
            vehicle.current_status = 'available'
            vehicle.save()
        
        return JsonResponse({
            'success': True,
            'message': 'You are now online and available for rides'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def api_go_offline(request):
    """API endpoint for driver to go offline"""
    if request.user.user_type != 'driver':
        return JsonResponse({
            'success': False,
            'error': 'Only drivers can go offline'
        }, status=403)
    
    try:
        driver = request.user
        vehicles = Vehicle.objects.filter(owner=driver)
        
        for vehicle in vehicles:
            vehicle.is_available = False
            vehicle.current_status = 'offline'
            vehicle.save()
        
        return JsonResponse({
            'success': True,
            'message': 'You are now offline'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_http_methods(["GET"])
@login_required
def api_fare_estimate(request):
    """API endpoint to get fare estimate"""
    try:
        pickup_lat = float(request.GET.get('pickup_lat', 0))
        pickup_lng = float(request.GET.get('pickup_lng', 0))
        dest_lat = float(request.GET.get('dest_lat', 0))
        dest_lng = float(request.GET.get('dest_lng', 0))
        vehicle_type_id = request.GET.get('vehicle_type_id')
        
        if pickup_lat == 0 or pickup_lng == 0 or dest_lat == 0 or dest_lng == 0:
            return JsonResponse({
                'success': False,
                'error': 'Valid coordinates required'
            }, status=400)
        
        # Calculate distance
        distance_km = EnhancedLocationService.calculate_distance(
            pickup_lat, pickup_lng, dest_lat, dest_lng
        )
        
        # Estimate duration (simplified)
        duration_minutes = max(5, distance_km * 3)  # 3 minutes per km
        
        # Get fare estimates for all vehicle types or specific one
        if vehicle_type_id:
            vehicle_types = VehicleType.objects.filter(id=vehicle_type_id)
        else:
            vehicle_types = VehicleType.objects.filter(is_active=True)
        
        estimates = []
        for vt in vehicle_types:
            fare = EnhancedRideService.calculate_fare(
                vt, distance_km, duration_minutes, 1.0, 1, 0, 'ride_hailing'
            )
            
            estimates.append({
                'vehicle_type_id': vt.id,
                'vehicle_type_name': vt.name,
                'vehicle_category': vt.category,
                'icon': vt.icon,
                'fare': fare,
                'distance_km': distance_km,
                'duration_minutes': duration_minutes,
                'base_fare': float(vt.base_fare),
                'per_km_rate': float(vt.per_km_rate),
            })
        
        return JsonResponse({
            'success': True,
            'estimates': estimates,
            'distance_km': distance_km,
            'duration_minutes': duration_minutes,
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)