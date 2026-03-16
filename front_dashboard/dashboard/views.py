from django.shortcuts import render,redirect,get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from userauth.models import Profile
import os
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Sum, Avg, Q
from datetime import datetime, timedelta
from admin.rides.models import Ride, RideRequest, Vehicle, Payment,ServiceRequest
from django.contrib.auth import get_user_model
User = get_user_model()

import json
from userauth.models import Profile
# Create your views here.
@login_required(login_url='userauth:login')
def index(request):
    return render(request, 'front_dashboard/dashboard/index.html')

@login_required(login_url='userauth:login')
def profile(request):
    data = {}
    data['countries'] = [
                    "Australia", "Bangladesh", "Belarus", "Brazil", "Canada", "China", "France", "Germany",
                    "India", "Indonesia", "Israel", "Italy", "Japan", "Korea, Republic of", "Mexico",
                    "Philippines", "Russian Federation", "South Africa", "Thailand", "Turkey", "Ukraine",
                    "United Arab Emirates", "United Kingdom", "United States"
                ]
    return render(request, 'front_dashboard/dashboard/profile.html', data)

@login_required(login_url='userauth:login')
def upload_profile_image(request):
    if request.method == 'POST':

        # Check if image is provided
        if 'image' not in request.FILES:
            return JsonResponse({
                'status': 'error',
                'message': 'No image file provided'
            }, status=400)

        image_file = request.FILES['image']

        try:
            # Get or create the user's profile
            profile, created = Profile.objects.get_or_create(user=request.user)

            # Delete old image if it exists
            if profile.profile_picture and os.path.exists(os.path.join(settings.MEDIA_ROOT, profile.profile_picture.name)):
                os.remove(os.path.join(settings.MEDIA_ROOT, profile.profile_picture.name))

            # Save the new image to profile_picture field
            profile.profile_picture = image_file
            profile.save()

            # Get the URL of the saved image
            image_url = profile.profile_picture.url

            return JsonResponse({
                'status': 'success',
                'message': 'Image uploaded successfully',
                'image_url': image_url
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Error uploading image: {str(e)}'
            }, status=500)

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=405)

@login_required(login_url='userauth:login')
def change_password(request):
    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')
        current_password = request.POST.get('currentPassword')
        
        # Validation
        if not password or not confirm_password or not current_password:
            return JsonResponse({
                'status': 'error',
                'message': 'Current password, new password and confirm password fields are required!'
            }, status=400)

        # Check if current password is correct
        if not request.user.check_password(current_password):
            return JsonResponse({
                'status': 'error',
                'message': 'Current password is incorrect.'
            }, status=400)        
        
        if password != confirm_password:
            return JsonResponse({
                'status': 'error',
                'message': 'Passwords do not match'
            }, status=400)

        if len(password) < 8:  # Example: Minimum length check
            return JsonResponse({
                'status': 'error',
                'message': 'Password must be at least 8 characters long'
            }, status=400)

        try:
            # Update the user's password
            user = request.user
            user.set_password(password)  # Hashes the password
            user.save()

            # Keep the user logged in after password change
            update_session_auth_hash(request, user)

            return JsonResponse({
                'status': 'success',
                'message': 'Password updated successfully'
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Error updating password: {str(e)}'
            }, status=500)

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=405)

@login_required(login_url='userauth:login')
def update_profile(request):
    if request.method == 'POST':
        # Get form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        state = request.POST.get('state')
        country = request.POST.get('country')
        city = request.POST.get('city')
        zipcode = request.POST.get('zipcode')
        # social_media_link = request.POST.get('social_media_link')
        # service_types = request.POST.getlist('service_types')
        # bio = request.POST.get('bio')
        

        # Validation (customize as needed)
        # if not bio:
        #     return JsonResponse({
        #         'status': 'error',
        #         'message': 'Bio is required'
        #     }, status=400)

        try:
            # Update User model fields
            user = request.user
            user.first_name = first_name or ''
            user.last_name = last_name or ''
            user.save()

            # Get or create Profile and update fields
            profile, created = Profile.objects.get_or_create(user=user)
            profile.phone = phone 
            # profile.bio = bio
            profile.address = address or ''
            profile.city = city or ''
            profile.zipcode = zipcode or ''
            profile.country = country or ''
            profile.state = state or ''
            # profile.social_media_link = social_media_link or ''
            
            # Convert array to comma-separated string
            # if service_types:
            #     profile.service_types = ','.join(service_types)
            # else:
            #     profile.service_types = ''

            # return dd(profile)

            profile.save()

            return JsonResponse({
                'status': 'success',
                'message': 'Profile updated successfully'
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Error updating profile: {str(e)}'
            }, status=500)

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=405)





# ============================
# MAIN DASHBOARD
# ============================

@login_required
def dashboard(request):
    """Main dashboard (role-based)"""
    user = request.user
    
    if user.user_type == 'customer':
        return customer_dashboard(request)
    elif user.user_type == 'driver':
        return driver_dashboard(request)
    elif user.user_type == 'admin' or user.is_staff:
        return admin_dashboard(request)
    else:
        return render(request, 'dashboard/home.html')

@login_required
def dashboard_home(request):
    """Dashboard home page"""
    user = request.user
    
    context = {
        'user': user,
        'dashboard_type': user.user_type,
    }
    
    return render(request, 'dashboard/home.html', context)

# ============================
# CUSTOMER DASHBOARD
# ============================

@login_required
def customer_dashboard(request):
    """Customer dashboard"""
    if request.user.user_type != 'customer':
        return redirect('dashboard:dashboard')
    
    user = request.user
    
    # Get recent rides
    recent_rides = ServiceRequest.objects.filter(
        customer=user
    ).order_by('-requested_at')[:5]
    
    # Get active ride
    active_ride = ServiceRequest.objects.filter(
        customer=user,
        status__in=['accepted', 'arrived', 'started', 'in_progress']
    ).first()
    
    # Statistics
    total_rides = ServiceRequest.objects.filter(customer=user).count()
    completed_rides = ServiceRequest.objects.filter(
        customer=user, 
        status='completed'
    ).count()
    
    total_spent = ServiceRequest.objects.filter(
        customer=user, 
        status='completed'
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    context = {
        'user': user,
        'recent_rides': recent_rides,
        'active_ride': active_ride,
        'total_rides': total_rides,
        'completed_rides': completed_rides,
        'total_spent': total_spent,
        'dashboard_type': 'customer',
    }
    
    return render(request, 'dashboard/customer_dashboard.html', context)

@login_required
def customer_rides(request):
    """Customer ride history"""
    if request.user.user_type != 'customer':
        return redirect('dashboard:dashboard')
    
    user = request.user
    rides = ServiceRequest.objects.filter(customer=user).order_by('-requested_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        rides = rides.filter(status=status)
    
    # Filter by date
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if date_from:
        rides = rides.filter(requested_at__date__gte=date_from)
    if date_to:
        rides = rides.filter(requested_at__date__lte=date_to)
    
    context = {
        'rides': rides,
        'user': user,
        'status_choices': ServiceRequest.STATUS_CHOICES,
    }
    
    return render(request, 'dashboard/customer_rides.html', context)

@login_required
def customer_payments(request):
    """Customer payment history"""
    if request.user.user_type != 'customer':
        return redirect('dashboard:dashboard')
    
    user = request.user
    
    # Get payments via rides
    rides_with_payments = ServiceRequest.objects.filter(
        customer=user,
        status='completed'
    ).order_by('-completed_at')
    
    context = {
        'rides': rides_with_payments,
        'user': user,
    }
    
    return render(request, 'dashboard/customer_payments.html', context)

@login_required
def customer_favorites(request):
    """Customer favorite drivers/locations"""
    if request.user.user_type != 'customer':
        return redirect('dashboard:dashboard')
    
    # This would be implemented with a Favorites model
    # For now, return empty
    
    context = {
        'user': request.user,
    }
    
    return render(request, 'dashboard/customer_favorites.html', context)

@login_required
def customer_settings(request):
    """Customer settings"""
    if request.user.user_type != 'customer':
        return redirect('dashboard:dashboard')
    
    context = {
        'user': request.user,
    }
    
    return render(request, 'dashboard/customer_settings.html', context)

# ============================
# DRIVER DASHBOARD
# ============================

@login_required
def driver_dashboard(request):
    """Driver dashboard"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    user = request.user
    
    # Get driver's vehicles
    vehicles = Vehicle.objects.filter(owner=user).select_related('vehicle_type')
    
    # Get active service
    active_service = ServiceRequest.objects.filter(
        assigned_driver=user,
        status__in=['accepted', 'arrived', 'started', 'in_progress']
    ).first()
    
    # Today's earnings
    today = datetime.now().date()
    today_earnings = ServiceRequest.objects.filter(
        assigned_driver=user,
        status='completed',
        completed_at__date=today
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # Weekly earnings
    week_ago = today - timedelta(days=7)
    weekly_earnings = ServiceRequest.objects.filter(
        assigned_driver=user,
        status='completed',
        completed_at__date__gte=week_ago
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # Statistics
    total_rides = ServiceRequest.objects.filter(assigned_driver=user, status='completed').count()
    total_earnings = ServiceRequest.objects.filter(
        assigned_driver=user, 
        status='completed'
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # Get average rating
    ratings = Rating.objects.filter(ride__assigned_driver=user, driver_rating__isnull=False)
    if ratings:
        avg_rating = sum([r.driver_rating for r in ratings]) / len(ratings)
    else:
        avg_rating = 0
    
    context = {
        'user': user,
        'vehicles': vehicles,
        'active_service': active_service,
        'today_earnings': today_earnings,
        'weekly_earnings': weekly_earnings,
        'total_rides': total_rides,
        'total_earnings': total_earnings,
        'avg_rating': round(avg_rating, 1),
        'total_ratings': ratings.count(),
        'dashboard_type': 'driver',
    }
    
    return render(request, 'dashboard/driver_dashboard.html', context)

@login_required
def driver_rides(request):
    """Driver ride history"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    user = request.user
    rides = ServiceRequest.objects.filter(assigned_driver=user).order_by('-requested_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        rides = rides.filter(status=status)
    
    # Filter by date
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if date_from:
        rides = rides.filter(requested_at__date__gte=date_from)
    if date_to:
        rides = rides.filter(requested_at__date__lte=date_to)
    
    context = {
        'rides': rides,
        'user': user,
        'status_choices': ServiceRequest.STATUS_CHOICES,
    }
    
    return render(request, 'dashboard/driver_rides.html', context)

@login_required
def driver_earnings(request):
    """Driver earnings report"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    user = request.user
    
    # Filter by date range
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    rides = ServiceRequest.objects.filter(
        assigned_driver=user,
        status='completed'
    )
    
    if date_from:
        rides = rides.filter(completed_at__date__gte=date_from)
    if date_to:
        rides = rides.filter(completed_at__date__lte=date_to)
    
    # Calculate totals
    total_earnings = sum([ride.fare_estimate for ride in rides if ride.fare_estimate])
    total_rides = rides.count()
    avg_earnings = total_earnings / total_rides if total_rides > 0 else 0
    
    # Group by day for chart
    daily_earnings = {}
    for ride in rides:
        if ride.completed_at:
            day = ride.completed_at.date()
            if day not in daily_earnings:
                daily_earnings[day] = 0
            daily_earnings[day] += float(ride.fare_estimate) if ride.fare_estimate else 0
    
    context = {
        'rides': rides.order_by('-completed_at'),
        'total_earnings': total_earnings,
        'total_rides': total_rides,
        'avg_earnings': avg_earnings,
        'daily_earnings': daily_earnings,
        'date_from': date_from,
        'date_to': date_to,
        'user': user,
    }
    
    return render(request, 'dashboard/driver_earnings.html', context)

@login_required
def driver_rating(request):
    """Driver ratings and reviews"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    user = request.user
    ratings = Rating.objects.filter(
        ride__assigned_driver=user, 
        driver_rating__isnull=False
    ).select_related('ride', 'ride__customer').order_by('-created_at')
    
    # Calculate average
    if ratings:
        avg_rating = sum([r.driver_rating for r in ratings]) / len(ratings)
    else:
        avg_rating = 0
    
    # Rating distribution
    rating_dist = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for rating in ratings:
        if rating.driver_rating in rating_dist:
            rating_dist[rating.driver_rating] += 1
    
    context = {
        'user': user,
        'ratings': ratings,
        'avg_rating': round(avg_rating, 1),
        'total_ratings': ratings.count(),
        'rating_dist': rating_dist,
    }
    
    return render(request, 'dashboard/driver_rating.html', context)

@login_required
def driver_vehicles(request):
    """Driver vehicle management"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    user = request.user
    vehicles = Vehicle.objects.filter(owner=user).select_related('vehicle_type')
    
    context = {
        'vehicles': vehicles,
        'user': user,
    }
    
    return render(request, 'dashboard/driver_vehicles.html', context)

@login_required
def driver_documents(request):
    """Driver documents"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    # This would show driver documents
    # For now, return empty
    
    context = {
        'user': request.user,
    }
    
    return render(request, 'dashboard/driver_documents.html', context)

@login_required
def driver_settings(request):
    """Driver settings"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    context = {
        'user': request.user,
    }
    
    return render(request, 'dashboard/driver_settings.html', context)

# ============================
# ADMIN DASHBOARD
# ============================

@staff_member_required
def admin_dashboard(request):
    """Admin dashboard"""
    # Overall statistics
    total_users = User.objects.count()
    total_drivers = User.objects.filter(user_type='driver').count()
    total_customers = User.objects.filter(user_type='customer').count()
    total_rides = ServiceRequest.objects.count()
    total_vehicles = Vehicle.objects.count()
    
    # Today's statistics
    today = datetime.now().date()
    today_rides = ServiceRequest.objects.filter(requested_at__date=today).count()
    today_completed = ServiceRequest.objects.filter(status='completed', completed_at__date=today).count()
    today_revenue = ServiceRequest.objects.filter(
        status='completed',
        completed_at__date=today
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # Weekly statistics
    week_ago = today - timedelta(days=7)
    weekly_rides = ServiceRequest.objects.filter(requested_at__date__gte=week_ago).count()
    weekly_revenue = ServiceRequest.objects.filter(
        status='completed',
        completed_at__date__gte=week_ago
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # Ride status breakdown
    ride_status_counts = ServiceRequest.objects.values('status').annotate(count=Count('id'))
    
    # Recent rides
    recent_rides = ServiceRequest.objects.select_related('customer', 'assigned_driver').order_by('-requested_at')[:10]
    
    # Recent users
    recent_users = User.objects.order_by('-date_joined')[:10]
    
    # Top drivers
    top_drivers = User.objects.filter(
        user_type='driver'
    ).annotate(
        total_rides=Count('servicerequest', filter=Q(servicerequest__status='completed')),
        total_earnings=Sum('servicerequest__fare_estimate', filter=Q(servicerequest__status='completed'))
    ).order_by('-total_earnings')[:10]
    
    context = {
        'total_users': total_users,
        'total_drivers': total_drivers,
        'total_customers': total_customers,
        'total_rides': total_rides,
        'total_vehicles': total_vehicles,
        'today_rides': today_rides,
        'today_completed': today_completed,
        'today_revenue': today_revenue,
        'weekly_rides': weekly_rides,
        'weekly_revenue': weekly_revenue,
        'ride_status_counts': ride_status_counts,
        'recent_rides': recent_rides,
        'recent_users': recent_users,
        'top_drivers': top_drivers,
        'dashboard_type': 'admin',
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)

@staff_member_required
def user_management(request):
    """Admin user management"""
    users = User.objects.all().order_by('-date_joined')
    
    # Filter by user type
    user_type = request.GET.get('user_type')
    if user_type:
        users = users.filter(user_type=user_type)
    
    # Search
    search = request.GET.get('search')
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )
    
    context = {
        'users': users,
        'user_types': User.USER_TYPE_CHOICES,
    }
    
    return render(request, 'dashboard/user_management.html', context)

@staff_member_required
def ride_management(request):
    """Admin ride management"""
    rides = ServiceRequest.objects.select_related('customer', 'assigned_driver').order_by('-requested_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        rides = rides.filter(status=status)
    
    # Filter by date
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if date_from:
        rides = rides.filter(requested_at__date__gte=date_from)
    if date_to:
        rides = rides.filter(requested_at__date__lte=date_to)
    
    # Filter by service type
    service_type = request.GET.get('service_type')
    if service_type:
        rides = rides.filter(service_type=service_type)
    
    context = {
        'rides': rides,
        'status_choices': ServiceRequest.STATUS_CHOICES,
        'service_types': ServiceRequest.SERVICE_TYPES,
    }
    
    return render(request, 'dashboard/ride_management.html', context)

@staff_member_required
def payment_management(request):
    """Admin payment management"""
    # This would show all payments
    # For now, show completed rides
    
    rides = ServiceRequest.objects.filter(
        status='completed'
    ).select_related('customer', 'assigned_driver').order_by('-completed_at')
    
    total_revenue = sum([ride.fare_estimate for ride in rides if ride.fare_estimate])
    
    context = {
        'rides': rides,
        'total_revenue': total_revenue,
    }
    
    return render(request, 'dashboard/payment_management.html', context)

@staff_member_required
def reports(request):
    """Admin reports"""
    # Generate various reports
    today = datetime.now().date()
    
    # Daily report
    daily_rides = ServiceRequest.objects.filter(requested_at__date=today).count()
    daily_revenue = ServiceRequest.objects.filter(
        status='completed',
        completed_at__date=today
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # Weekly report
    week_ago = today - timedelta(days=7)
    weekly_rides = ServiceRequest.objects.filter(requested_at__date__gte=week_ago).count()
    weekly_revenue = ServiceRequest.objects.filter(
        status='completed',
        completed_at__date__gte=week_ago
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # Monthly report
    month_ago = today - timedelta(days=30)
    monthly_rides = ServiceRequest.objects.filter(requested_at__date__gte=month_ago).count()
    monthly_revenue = ServiceRequest.objects.filter(
        status='completed',
        completed_at__date__gte=month_ago
    ).aggregate(total=Sum('fare_estimate'))['total'] or 0
    
    # User growth
    new_users_today = User.objects.filter(date_joined__date=today).count()
    new_users_week = User.objects.filter(date_joined__date__gte=week_ago).count()
    new_users_month = User.objects.filter(date_joined__date__gte=month_ago).count()
    
    context = {
        'daily_rides': daily_rides,
        'daily_revenue': daily_revenue,
        'weekly_rides': weekly_rides,
        'weekly_revenue': weekly_revenue,
        'monthly_rides': monthly_rides,
        'monthly_revenue': monthly_revenue,
        'new_users_today': new_users_today,
        'new_users_week': new_users_week,
        'new_users_month': new_users_month,
    }
    
    return render(request, 'dashboard/reports.html', context)

@staff_member_required
def admin_settings(request):
    """Admin settings"""
    context = {
        # Add admin settings here
    }
    
    return render(request, 'dashboard/admin_settings.html', context)

# ============================
# COMMON FEATURES
# ============================

@login_required
def ride_history(request):
    """Ride history for all users"""
    user = request.user
    
    if user.user_type == 'customer':
        rides = ServiceRequest.objects.filter(customer=user).order_by('-requested_at')
    elif user.user_type == 'driver':
        rides = ServiceRequest.objects.filter(assigned_driver=user).order_by('-requested_at')
    else:
        rides = ServiceRequest.objects.none()
    
    context = {
        'rides': rides,
        'user': user,
    }
    
    return render(request, 'front_dashboard/dashboard/ride_history.html', context)

@login_required
def earnings(request):
    """Earnings report (for drivers)"""
    if request.user.user_type != 'driver':
        return redirect('dashboard:dashboard')
    
    return driver_earnings(request)

@login_required
def notifications(request):
    """User notifications"""
    # This would show user notifications
    # For now, return empty
    
    context = {
        'user': request.user,
    }
    
    return render(request, 'dashboard/notifications.html', context)

@login_required
def messages(request):
    """User messages"""
    # This would show user messages
    # For now, return empty
    
    context = {
        'user': request.user,
    }
    
    return render(request, 'dashboard/messages.html', context)

@login_required
def help_center(request):
    """Help center"""
    faqs = [
        {'question': 'How to request a ride?', 'answer': 'Go to Request Service page...'},
        {'question': 'How to become a driver?', 'answer': 'Register as a driver...'},
        {'question': 'Payment methods?', 'answer': 'We accept cash, card, and digital wallets...'},
    ]
    
    context = {
        'faqs': faqs,
        'user': request.user,
    }
    
    return render(request, 'dashboard/help_center.html', context)

# ============================
# ANALYTICS
# ============================

@staff_member_required
def analytics_overview(request):
    """Analytics overview"""
    # Add analytics data here
    context = {}
    return render(request, 'dashboard/analytics/overview.html', context)

@staff_member_required
def analytics_rides(request):
    """Ride analytics"""
    context = {}
    return render(request, 'dashboard/analytics/rides.html', context)

@staff_member_required
def analytics_revenue(request):
    """Revenue analytics"""
    context = {}
    return render(request, 'dashboard/analytics/revenue.html', context)

@staff_member_required
def analytics_users(request):
    """User analytics"""
    context = {}
    return render(request, 'dashboard/analytics/users.html', context)

@staff_member_required
def analytics_drivers(request):
    """Driver analytics"""
    context = {}
    return render(request, 'dashboard/analytics/drivers.html', context)

# ============================
# REPORTS
# ============================

@staff_member_required
def daily_report(request):
    """Daily report"""
    context = {}
    return render(request, 'dashboard/reports/daily.html', context)

@staff_member_required
def weekly_report(request):
    """Weekly report"""
    context = {}
    return render(request, 'dashboard/reports/weekly.html', context)

@staff_member_required
def monthly_report(request):
    """Monthly report"""
    context = {}
    return render(request, 'dashboard/reports/monthly.html', context)

@staff_member_required
def custom_report(request):
    """Custom report"""
    context = {}
    return render(request, 'dashboard/reports/custom.html', context)

@staff_member_required
def export_report(request):
    """Export report"""
    context = {}
    return render(request, 'dashboard/reports/export.html', context)

# ============================
# DETAIL PAGES
# ============================

@login_required
def ride_detail(request, ride_id):
    """Ride details"""
    ride = get_object_or_404(ServiceRequest, id=ride_id)
    
    # Check permission
    if (request.user != ride.customer and 
        request.user != ride.assigned_driver and 
        not request.user.is_staff):
        return redirect('dashboard:dashboard')
    
    context = {
        'ride': ride,
    }
    
    return render(request, 'dashboard/ride_detail.html', context)

@login_required
def ride_invoice(request, ride_id):
    """Ride invoice"""
    ride = get_object_or_404(ServiceRequest, id=ride_id)
    
    # Check permission
    if request.user != ride.customer and not request.user.is_staff:
        return redirect('dashboard:dashboard')
    
    context = {
        'ride': ride,
    }
    
    return render(request, 'dashboard/ride_invoice.html', context)

@login_required
def ride_receipt(request, ride_id):
    """Ride receipt"""
    ride = get_object_or_404(ServiceRequest, id=ride_id)
    
    # Check permission
    if request.user != ride.customer and not request.user.is_staff:
        return redirect('dashboard:dashboard')
    
    context = {
        'ride': ride,
    }
    
    return render(request, 'dashboard/ride_receipt.html', context)

@staff_member_required
def user_detail(request, user_id):
    """User details (admin)"""
    user = get_object_or_404(User, id=user_id)
    
    # Get user's rides
    if user.user_type == 'customer':
        rides = ServiceRequest.objects.filter(customer=user).order_by('-requested_at')
    elif user.user_type == 'driver':
        rides = ServiceRequest.objects.filter(assigned_driver=user).order_by('-requested_at')
    else:
        rides = ServiceRequest.objects.none()
    
    context = {
        'user_detail': user,
        'rides': rides,
    }
    
    return render(request, 'dashboard/user_detail.html', context)

@staff_member_required
def user_ride_history(request, user_id):
    """User ride history (admin)"""
    user = get_object_or_404(User, id=user_id)
    
    if user.user_type == 'customer':
        rides = ServiceRequest.objects.filter(customer=user).order_by('-requested_at')
    elif user.user_type == 'driver':
        rides = ServiceRequest.objects.filter(assigned_driver=user).order_by('-requested_at')
    else:
        rides = ServiceRequest.objects.none()
    
    context = {
        'user': user,
        'rides': rides,
    }
    
    return render(request, 'dashboard/user_ride_history.html', context)

@staff_member_required
def user_payments(request, user_id):
    """User payments (admin)"""
    user = get_object_or_404(User, id=user_id)
    
    if user.user_type == 'customer':
        rides = ServiceRequest.objects.filter(customer=user, status='completed').order_by('-completed_at')
    else:
        rides = ServiceRequest.objects.none()
    
    context = {
        'user': user,
        'rides': rides,
    }
    
    return render(request, 'dashboard/user_payments.html', context)

@staff_member_required
def driver_detail(request, driver_id):
    """Driver details (admin)"""
    driver = get_object_or_404(User, id=driver_id, user_type='driver')
    
    # Get driver statistics
    rides = ServiceRequest.objects.filter(assigned_driver=driver).order_by('-requested_at')
    total_earnings = sum([ride.fare_estimate for ride in rides.filter(status='completed') if ride.fare_estimate])
    
    # Get vehicles
    vehicles = Vehicle.objects.filter(owner=driver)
    
    # Get ratings
    ratings = Rating.objects.filter(ride__assigned_driver=driver, driver_rating__isnull=False)
    
    context = {
        'driver': driver,
        'rides': rides,
        'total_earnings': total_earnings,
        'vehicles': vehicles,
        'ratings': ratings,
    }
    
    return render(request, 'dashboard/driver_detail.html', context)

@staff_member_required
def driver_performance(request, driver_id):
    """Driver performance (admin)"""
    driver = get_object_or_404(User, id=driver_id, user_type='driver')
    
    context = {
        'driver': driver,
    }
    
    return render(request, 'dashboard/driver_performance.html', context)

@staff_member_required
def driver_document_list(request, driver_id):
    """Driver documents (admin)"""
    driver = get_object_or_404(User, id=driver_id, user_type='driver')
    
    context = {
        'driver': driver,
    }
    
    return render(request, 'dashboard/driver_document_list.html', context)