import pusher
import math
import json
import threading
import time
from datetime import datetime, timedelta
from django.conf import settings
from django.db.models import Q
from geopy.distance import distance
from geopy.geocoders import Nominatim
import requests
from concurrent.futures import ThreadPoolExecutor
from django.contrib.auth import get_user_model
from .models import Vehicle, DriverServicePreference,Ride, RideRequest, DriverLocation,RideTracking,VehicleType,ServiceRequest
from django.utils import timezone
User = get_user_model()
# Initialize Pusher
pusher_client = pusher.Pusher(
    app_id=settings.PUSHER_APP_ID,
    key=settings.PUSHER_KEY,
    secret=settings.PUSHER_SECRET,
    cluster=settings.PUSHER_CLUSTER,
    ssl=True
)


executor = ThreadPoolExecutor(max_workers=10)

class LocationService:
    """Service for location-based operations"""
    
    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        """Calculate distance between two points in kilometers using Haversine formula"""
        # Convert decimal degrees to radians
        lat1, lon1, lat2, lon2 = map(math.radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
        
        # Haversine formula
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        r = 6371  # Radius of earth in kilometers
        
        return c * r
    
    @staticmethod
    def get_address_from_coordinates(lat, lng):
        """Reverse geocode coordinates to get address"""
        try:
            geolocator = Nominatim(user_agent="ride_platform")
            location = geolocator.reverse(f"{lat}, {lng}")
            return location.address if location else ""
        except Exception:
            return ""
    
    @staticmethod
    def get_coordinates_from_address(address):
        """Geocode address to get coordinates"""
        try:
            geolocator = Nominatim(user_agent="ride_platform")
            location = geolocator.geocode(address)
            if location:
                return location.latitude, location.longitude
            return None, None
        except Exception:
            return None, None
    
    @staticmethod
    def get_nearby_drivers(lat, lng, radius_km=5, limit=20):
        """Find drivers within specified radius"""
        # Get all online drivers
        driver_locations = DriverLocation.objects.filter(
            is_online=True,
            latitude__isnull=False,
            longitude__isnull=False
        ).select_related('driver')
        
        nearby_drivers = []
        for driver_loc in driver_locations:
            dist = LocationService.calculate_distance(
                lat, lng,
                driver_loc.latitude, driver_loc.longitude
            )
            
            if dist <= radius_km:
                # Get driver details
                driver = driver_loc.driver
                
                # Check if driver has valid documents (simplified for now)
                # You should implement proper document checking
                nearby_drivers.append({
                    'driver': driver,
                    'driver_location': driver_loc,
                    'distance_km': dist,
                })
        
        # Sort by distance and limit results
        nearby_drivers.sort(key=lambda x: x['distance_km'])
        return nearby_drivers[:limit]
    
    @staticmethod
    def is_driver_eligible(driver):
        """Check if driver is eligible to accept rides"""
        # Simplified: return True for now
        # Implement proper document checking here
        return True
    
    @staticmethod
    def get_directions(origin_lat, origin_lng, dest_lat, dest_lng, mode='driving'):
        """Get directions between two points using Google Maps API"""
        if not settings.GOOGLE_MAPS_API_KEY:
            return None
        
        url = "https://maps.googleapis.com/maps/api/directions/json"
        params = {
            'origin': f'{origin_lat},{origin_lng}',
            'destination': f'{dest_lat},{dest_lng}',
            'mode': mode,
            'key': settings.GOOGLE_MAPS_API_KEY,
            'alternatives': 'true'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data['status'] == 'OK' and data['routes']:
                route = data['routes'][0]
                leg = route['legs'][0]
                
                return {
                    'distance_meters': leg['distance']['value'],
                    'distance_text': leg['distance']['text'],
                    'duration_seconds': leg['duration']['value'],
                    'duration_text': leg['duration']['text'],
                    'polyline': route['overview_polyline']['points'],
                    'steps': leg['steps'],
                    'start_location': leg['start_location'],
                    'end_location': leg['end_location']
                }
        except Exception as e:
            print(f"Error getting directions: {e}")
        
        return None
    
    @staticmethod
    def calculate_eta(driver_lat, driver_lng, pickup_lat, pickup_lng):
        """Calculate estimated time of arrival"""
        directions = LocationService.get_directions(
            driver_lat, driver_lng,
            pickup_lat, pickup_lng
        )
        
        if directions:
            return directions['duration_seconds'] / 60  # Convert to minutes
        
        # Fallback: calculate based on distance and average speed
        distance_km = LocationService.calculate_distance(
            driver_lat, driver_lng,
            pickup_lat, pickup_lng
        )
        
        average_speed_kmh = 30  # Average city speed
        eta_minutes = (distance_km / average_speed_kmh) * 60
        
        return eta_minutes

class NotificationService:
    """Service for sending real-time notifications (renamed from PusherNotificationService)"""
    
    @staticmethod
    def send_ride_request_to_driver(driver_id, ride_data):
        """Send ride request notification to a specific driver"""
        try:
            channel = f"private-driver-{driver_id}"
            
            notification_data = {
                'type': 'ride_request',
                'ride_id': str(ride_data['ride_id']),
                'ride_request_id': ride_data['ride_request_id'],
                'customer_name': ride_data['customer_name'],
                'pickup_address': ride_data['pickup_address'],
                'pickup_lat': float(ride_data['pickup_lat']),
                'pickup_lng': float(ride_data['pickup_lng']),
                'dropoff_address': ride_data['dropoff_address'],
                'fare': float(ride_data['fare']),
                'distance_km': ride_data.get('distance_km', 0),
                'eta_minutes': ride_data.get('eta_minutes', 5),
                'timeout_seconds': 30,
                'sent_at': datetime.now().isoformat(),
                'message': 'New ride request!'
            }
            
            pusher_client.trigger(channel, 'ride_request', notification_data)
            return True
        except Exception as e:
            print(f"Error sending notification to driver {driver_id}: {e}")
            return False
    
    @staticmethod
    def send_ride_accepted_to_customer(customer_id, ride_data):
        """Notify customer that driver accepted the ride"""
        try:
            channel = f"private-customer-{customer_id}"
            
            notification_data = {
                'type': 'ride_accepted',
                'ride_id': str(ride_data['ride_id']),
                'driver_id': ride_data['driver_id'],
                'driver_name': ride_data['driver_name'],
                'driver_rating': ride_data.get('driver_rating', 4.5),
                'vehicle_info': ride_data.get('vehicle_info', ''),
                'eta_minutes': ride_data.get('eta_minutes', 5),
                'pickup_address': ride_data['pickup_address'],
                'message': 'Driver accepted your ride!',
                'accepted_at': datetime.now().isoformat()
            }
            
            pusher_client.trigger(channel, 'ride_accepted', notification_data)
            return True
        except Exception as e:
            print(f"Error notifying customer {customer_id}: {e}")
            return False
    
    @staticmethod
    def cancel_other_requests(ride_id, accepted_driver_id):
        """Cancel all other pending requests for a ride"""
        
        # Get all other pending requests
        other_requests = RideRequest.objects.filter(
            ride_id=ride_id,
            status='sent'
        ).exclude(driver_id=accepted_driver_id)
        
        for request in other_requests:
            request.status = 'cancelled'
            request.responded_at = datetime.now()
            request.save()
            
            # Notify other drivers
            try:
                channel = f"private-driver-{request.driver_id}"
                pusher_client.trigger(channel, 'ride_cancelled', {
                    'type': 'ride_cancelled',
                    'ride_id': str(ride_id),
                    'message': 'Ride accepted by another driver',
                    'cancelled_at': datetime.now().isoformat()
                })
            except Exception as e:
                print(f"Error cancelling request for driver {request.driver_id}: {e}")
    
    @staticmethod
    def send_driver_location_update(customer_id, driver_location_data):
        """Send driver location update to customer"""
        try:
            channel = f"private-customer-{customer_id}"
            
            pusher_client.trigger(channel, 'driver_location_update', {
                'type': 'driver_location_update',
                'driver_id': driver_location_data['driver_id'],
                'ride_id': driver_location_data['ride_id'],
                'lat': float(driver_location_data['lat']),
                'lng': float(driver_location_data['lng']),
                'heading': driver_location_data.get('heading'),
                'speed': driver_location_data.get('speed'),
                'eta_minutes': driver_location_data.get('eta_minutes'),
                'timestamp': datetime.now().isoformat()
            })
            return True
        except Exception as e:
            print(f"Error sending location update: {e}")
            return False

class RideService:
    """Main service for ride operations"""
    
    @staticmethod
    def create_ride(customer, ride_data):
        """Create a new ride request"""
        
        
        # Calculate fare (simplified)
        base_fare = 2.50
        distance_fare = float(ride_data['distance_km']) * 1.20
        total_fare = base_fare + distance_fare
        
        # Create ride
        ride = Ride.objects.create(
            customer=customer,
            pickup_address=ride_data['pickup_address'],
            pickup_latitude=ride_data['pickup_lat'],
            pickup_longitude=ride_data['pickup_lng'],
            dropoff_address=ride_data['dropoff_address'],
            dropoff_latitude=ride_data['dropoff_lat'],
            dropoff_longitude=ride_data['dropoff_lng'],
            distance_km=ride_data['distance_km'],
            estimated_duration_minutes=ride_data['eta_minutes'],
            base_fare=base_fare,
            distance_fare=distance_fare,
            time_fare=0,
            total_fare=total_fare,
            platform_commission=total_fare * 0.20,
            driver_earnings=total_fare * 0.80,
            status='searching'
        )
        
        # Create tracking record
        RideTracking.objects.create(ride=ride)
        
        # Find nearby drivers
        nearby_drivers = LocationService.get_nearby_drivers(
            ride_data['pickup_lat'],
            ride_data['pickup_lng'],
            radius_km=5
        )
        
        if not nearby_drivers:
            ride.status = 'no_drivers'
            ride.save()
            return ride, []
        
        # Send requests to nearby drivers
        ride_requests = []
        for driver_info in nearby_drivers:
            driver = driver_info['driver']
            
            # Calculate ETA for this driver
            eta_minutes = LocationService.calculate_eta(
                driver_info['driver_location'].latitude,
                driver_info['driver_location'].longitude,
                ride_data['pickup_lat'],
                ride_data['pickup_lng']
            )
            
            # Create ride request
            ride_request = RideRequest.objects.create(
                ride=ride,
                driver=driver,
                expires_at=datetime.now() + timedelta(seconds=30)
            )
            
            # Prepare notification data
            notification_data = {
                'ride_id': ride.id,
                'ride_request_id': ride_request.id,
                'customer_name': customer.get_full_name() or customer.username,
                'pickup_address': ride_data['pickup_address'],
                'pickup_lat': ride_data['pickup_lat'],
                'pickup_lng': ride_data['pickup_lng'],
                'dropoff_address': ride_data['dropoff_address'],
                'fare': float(total_fare),
                'distance_km': driver_info['distance_km'],
                'eta_minutes': eta_minutes
            }
            
            # Send notification asynchronously
            executor.submit(
                NotificationService.send_ride_request_to_driver,
                driver.id,
                notification_data
            )
            
            ride_requests.append(ride_request)
        
        # Start timeout thread
        RideService._start_ride_timeout(ride.id)
        
        return ride, ride_requests
    
    @staticmethod
    def _start_ride_timeout(ride_id):
        """Start a timeout thread for ride requests"""
        def timeout_function():
            time.sleep(30)  # 30 seconds timeout
            try:
                ride = Ride.objects.get(id=ride_id)
                if ride.status == 'searching':
                    # Expire all pending requests
                    RideRequest.objects.filter(
                        ride=ride,
                        status='sent'
                    ).update(
                        status='expired',
                        responded_at=timezone.now()
                    )
                    
                    ride.status = 'cancelled'
                    ride.cancelled_at = timezone.now()
                    ride.cancellation_reason = 'No driver accepted in time'
                    ride.save()
            except Ride.DoesNotExist:
                pass
        
        thread = threading.Thread(target=timeout_function)
        thread.daemon = True
        thread.start()
    
    @staticmethod
    def accept_ride(ride_id, driver_id):
        """Driver accepts a ride"""     
        try:
            ride = Ride.objects.get(id=ride_id)
            driver = User.objects.get(id=driver_id, user_type='driver')
            
            # Check if ride is still available
            if ride.status != 'searching':
                return None, "Ride no longer available"
            
            # Update ride
            ride.driver = driver
            ride.status = 'accepted'
            ride.accepted_at = timezone.now()
            ride.save()
            
            # Update driver location to offline for new requests
            DriverLocation.objects.filter(driver=driver).update(is_online=False)
            
            # Update ride request
            ride_request = RideRequest.objects.get(ride=ride, driver=driver)
            ride_request.status = 'accepted'
            ride_request.responded_at = timezone.now()
            ride_request.save()
            
            # Cancel other requests
            NotificationService.cancel_other_requests(ride_id, driver_id)
            
            # Prepare notification data for customer
            driver_profile = driver.profile
            vehicle = driver.vehicle_set.filter(is_active=True).first() if hasattr(driver, 'vehicle_set') else None
            
            notification_data = {
                'ride_id': str(ride.id),
                'driver_id': driver.id,
                'driver_name': driver.get_full_name() or driver.username,
                'driver_rating': float(driver_profile.average_rating) if driver_profile else 4.5,
                'vehicle_info': f"{vehicle.year} {vehicle.make} {vehicle.model} - {vehicle.license_plate}" if vehicle else "Vehicle info not available",
                'eta_minutes': 5,  # Calculate actual ETA
                'pickup_address': ride.pickup_address
            }
            
            # Send notification to customer
            executor.submit(
                NotificationService.send_ride_accepted_to_customer,
                ride.customer.id,
                notification_data
            )
            
            return ride, "Ride accepted successfully"
            
        except Exception as e:
            return None, str(e)
class EnhancedLocationService:
    """Enhanced location service with multi-vehicle support"""
    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        """Calculate distance between two points in kilometers"""
        # Convert decimal degrees to radians
        lat1, lon1, lat2, lon2 = map(math.radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
        # Haversine formula
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        r = 6371  # Radius of earth in kilometers
        return c * r
    @staticmethod
    def get_nearby_vehicles(lat, lng, radius_km=5, vehicle_category=None, service_type=None):
        """Find nearby vehicles with filtering by category and service type"""
        # Base query for online vehicles
        vehicles = Vehicle.objects.filter(
            is_active=True,
            is_available=True,
            current_status='available',
            current_latitude__isnull=False,
            current_longitude__isnull=False
        ).select_related('owner', 'vehicle_type')
        
        # Filter by vehicle category if specified
        if vehicle_category:
            vehicles = vehicles.filter(vehicle_type__category=vehicle_category)
        
        # Filter by service type if specified
        if service_type:
            # Get vehicle types suitable for this service
            suitable_categories = EnhancedLocationService.get_suitable_categories_for_service(service_type)
            vehicles = vehicles.filter(vehicle_type__category__in=suitable_categories)
        
        nearby_vehicles = []
        for vehicle in vehicles[:100]:  # Limit for performance
            try:
                dist = EnhancedLocationService.calculate_distance(
                    lat, lng,
                    vehicle.current_latitude, vehicle.current_longitude
                )
                
                if dist <= radius_km:
                    # Check driver preferences
                    try:
                        preference = DriverServicePreference.objects.get(driver=vehicle.owner)
                        if dist > float(preference.service_radius_km):
                            continue  # Skip if outside driver's service radius
                    except DriverServicePreference.DoesNotExist:
                        pass  # No preference set, include anyway
                    
                    vehicle_data = {
                        'vehicle': vehicle,
                        'distance_km': dist,
                        'eta_minutes': EnhancedLocationService.calculate_eta(
                            vehicle.current_latitude, vehicle.current_longitude,
                            lat, lng
                        ),
                        'owner': vehicle.owner,
                        'vehicle_type': vehicle.vehicle_type,
                        'rating': vehicle.average_rating,
                        'total_rides': vehicle.total_rides,
                    }
                    nearby_vehicles.append(vehicle_data)
            except Exception as e:
                print(f"Error processing vehicle {vehicle.id}: {e}")
                continue
        
        # Sort by distance
        nearby_vehicles.sort(key=lambda x: x['distance_km'])
        return nearby_vehicles
    
    @staticmethod
    def get_suitable_categories_for_service(service_type):
        """Get suitable vehicle categories for a given service type"""
        category_map = {
            'ride_hailing': ['bike', 'car', 'auto', 'luxury'],
            'package_delivery': ['bike', 'car', 'auto'],
            'goods_transport': ['van', 'loader', 'truck'],
            'furniture_move': ['van', 'loader', 'truck'],
            'vehicle_rental': ['bike', 'car', 'luxury'],
        }
        return category_map.get(service_type, [])
    
    @staticmethod
    def calculate_eta(driver_lat, driver_lng, pickup_lat, pickup_lng, vehicle_category=None):
        """Calculate estimated time of arrival based on vehicle type"""
        # Get base ETA from directions
        directions = EnhancedLocationService.get_directions(
            driver_lat, driver_lng,
            pickup_lat, pickup_lng
        )
        
        if directions:
            base_eta_minutes = directions['duration_seconds'] / 60
        else:
            # Fallback calculation
            distance_km = EnhancedLocationService.calculate_distance(
                driver_lat, driver_lng,
                pickup_lat, pickup_lng
            )
            base_eta_minutes = (distance_km / 30) * 60  # Assume 30km/h average
        
        # Adjust based on vehicle category
        category_speed_adjustment = {
            'bike': 0.8,    # Bikes are faster in traffic
            'car': 1.0,     # Standard speed
            'auto': 0.9,    # Auto rickshaws are slower
            'van': 1.2,     # Vans are slower
            'loader': 1.3,  # Loaders are slower
            'truck': 1.5,   # Trucks are slowest
            'luxury': 0.95, # Luxury cars are slightly faster
        }
        
        adjustment = category_speed_adjustment.get(vehicle_category, 1.0)
        return max(5, base_eta_minutes * adjustment)  # Minimum 5 minutes
    
    @staticmethod
    def get_directions(origin_lat, origin_lng, dest_lat, dest_lng, mode='driving'):
        """Get directions using Google Maps API"""
        if not settings.GOOGLE_MAPS_API_KEY:
            return None
        
        url = "https://maps.googleapis.com/maps/api/directions/json"
        params = {
            'origin': f'{origin_lat},{origin_lng}',
            'destination': f'{dest_lat},{dest_lng}',
            'mode': mode,
            'key': settings.GOOGLE_MAPS_API_KEY,
            'alternatives': 'true'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data['status'] == 'OK' and data['routes']:
                route = data['routes'][0]
                leg = route['legs'][0]
                
                return {
                    'distance_meters': leg['distance']['value'],
                    'distance_text': leg['distance']['text'],
                    'duration_seconds': leg['duration']['value'],
                    'duration_text': leg['duration']['text'],
                    'polyline': route['overview_polyline']['points'],
                    'start_location': leg['start_location'],
                    'end_location': leg['end_location']
                }
        except Exception as e:
            print(f"Error getting directions: {e}")
        
        return None
    
    @staticmethod
    def find_suitable_vehicles_for_request(service_request):
        """Find vehicles suitable for a specific service request"""
        # Determine suitable categories
        suitable_categories = EnhancedLocationService.get_suitable_categories_for_service(
            service_request.service_type
        )
        
        # Filter by passenger count for ride hailing
        if service_request.needs_passenger_vehicle:
            suitable_categories = [cat for cat in suitable_categories 
                                  if EnhancedLocationService.can_carry_passengers(cat, service_request.number_of_passengers)]
        
        # Filter by load capacity for goods transport
        if service_request.needs_goods_vehicle:
            suitable_categories = [cat for cat in suitable_categories 
                                  if EnhancedLocationService.can_carry_load(cat, float(service_request.load_weight_kg))]
        
        # Get nearby vehicles in suitable categories
        nearby_vehicles = []
        for category in suitable_categories:
            vehicles = EnhancedLocationService.get_nearby_vehicles(
                service_request.pickup_latitude,
                service_request.pickup_longitude,
                radius_km=10,  # Search radius
                vehicle_category=category
            )
            nearby_vehicles.extend(vehicles)
        
        # Sort by ETA
        nearby_vehicles.sort(key=lambda x: x['eta_minutes'])
        return nearby_vehicles
    
    @staticmethod
    def can_carry_passengers(vehicle_category, passenger_count):
        """Check if a vehicle category can carry given number of passengers"""
        passenger_capacity = {
            'bike': 2,      # Bike can carry rider + 1 pillion
            'car': 4,       # Standard car
            'auto': 3,      # Auto rickshaw
            'van': 8,       # Van
            'loader': 2,    # Loader (driver + helper)
            'truck': 3,     # Truck (driver + 2 helpers)
            'luxury': 4,    # Luxury car
        }
        return passenger_count <= passenger_capacity.get(vehicle_category, 0)
    
    @staticmethod
    def can_carry_load(vehicle_category, weight_kg):
        """Check if a vehicle category can carry given weight"""
        weight_capacity = {
            'bike': 50,     # Bike can carry small packages
            'car': 200,     # Car trunk capacity
            'auto': 300,    # Auto rickshaw
            'van': 1000,    # Van
            'loader': 2000, # Loader
            'truck': 5000,  # Truck
            'luxury': 200,  # Luxury car
        }
        return weight_kg <= weight_capacity.get(vehicle_category, 0)
    


class EnhancedRideService:
    """Enhanced ride service with multi-vehicle support"""
    
    @staticmethod
    def calculate_fare(vehicle_type, distance_km, duration_minutes, surge_multiplier=1.0, 
                      passenger_count=1, load_weight=0, service_type='ride_hailing'):
        """Calculate fare based on vehicle type and service"""
        # Base fare
        fare = vehicle_type.base_fare
        
        # Distance fare
        fare += float(distance_km) * float(vehicle_type.per_km_rate)
        
        # Time fare
        fare += duration_minutes * float(vehicle_type.per_minute_rate)
        
        # Additional charges
        if passenger_count > 1:
            fare += (passenger_count - 1) * 0.5  # Extra passenger charge
        
        if load_weight > 0:
            fare += float(load_weight) * 0.1  # Load charge per kg
        
        if service_type == 'goods_transport':
            fare += 50  # Base goods transport charge
        elif service_type == 'furniture_move':
            fare += 100  # Furniture moving charge
        
        # Apply surge
        fare *= float(surge_multiplier)
        
        # Ensure minimum fare
        fare = max(float(fare), float(vehicle_type.minimum_fare))
        
        return round(fare, 2)
    
    @staticmethod
    def create_service_request(customer, request_data):
        """Create a new service request with vehicle type selection"""
        # Get selected vehicle types
        selected_vehicle_type_ids = request_data.get('selected_vehicle_types', [])
        vehicle_types = VehicleType.objects.filter(id__in=selected_vehicle_type_ids)
        
        # Calculate fare estimates for each vehicle type
        fare_estimates = {}
        for vt in vehicle_types:
            fare = EnhancedRideService.calculate_fare(
                vt,
                request_data['distance_km'],
                request_data['eta_minutes'],
                surge_multiplier=1.0,
                passenger_count=request_data.get('passenger_count', 1),
                load_weight=float(request_data.get('load_weight_kg', 0)),
                service_type=request_data.get('service_type', 'ride_hailing')
            )
            fare_estimates[str(vt.id)] = fare
        
        # Create service request
        service_request = ServiceRequest.objects.create(
            customer=customer,
            service_type=request_data.get('service_type', 'ride_hailing'),
            number_of_passengers=request_data.get('passenger_count', 1),
            load_weight_kg=request_data.get('load_weight_kg', 0),
            load_description=request_data.get('load_description', ''),
            pickup_address=request_data['pickup_address'],
            pickup_latitude=request_data['pickup_lat'],
            pickup_longitude=request_data['pickup_lng'],
            dropoff_address=request_data['destination_address'],
            dropoff_latitude=request_data['destination_lat'],
            dropoff_longitude=request_data['destination_lng'],
            estimated_distance_km=request_data['distance_km'],
            estimated_duration_minutes=request_data['eta_minutes'],
            fare_estimate=min(fare_estimates.values()) if fare_estimates else 0,
            status='searching',
            special_instructions=request_data.get('special_instructions', ''),
            payment_method=request_data.get('payment_method', 'cash')
        )
        
        # Add requested vehicle types
        service_request.requested_vehicle_types.set(vehicle_types)
        
        # Find nearby suitable vehicles
        nearby_vehicles = EnhancedLocationService.find_suitable_vehicles_for_request(service_request)
        
        if not nearby_vehicles:
            service_request.status = 'no_providers'
            service_request.save()
            return service_request, []
        
        # Send notifications to suitable vehicles
        notifications_sent = EnhancedNotificationService.send_service_request_to_vehicles(
            service_request, nearby_vehicles
        )
        
        # Start timeout
        EnhancedRideService._start_request_timeout(service_request.id)
        
        return service_request, notifications_sent
    
    @staticmethod
    def _start_request_timeout(request_id):
        """Start timeout thread for service requests"""
        def timeout_function():
            time.sleep(45)  # 45 seconds timeout
            
            
            try:
                request = ServiceRequest.objects.get(id=request_id)
                if request.status == 'searching':
                    request.status = 'cancelled'
                    request.cancelled_at = timezone.now()
                    request.save()
                    
                    # Notify customer
                    EnhancedNotificationService.send_to_customer(
                        request.customer.id,
                        'request_timeout',
                        {
                            'request_id': str(request.id),
                            'message': 'No service provider accepted your request in time'
                        }
                    )
            except ServiceRequest.DoesNotExist:
                pass
        
        thread = threading.Thread(target=timeout_function)
        thread.daemon = True
        thread.start()

class EnhancedNotificationService:
    """Enhanced notification service for multiple vehicle types"""
    
    @staticmethod
    def send_service_request_to_vehicles(service_request, nearby_vehicles):
        """Send service request to multiple nearby vehicles"""
        notifications_sent = []
        
        for vehicle_data in nearby_vehicles[:15]:  # Limit to 15 nearest vehicles
            vehicle = vehicle_data['vehicle']
            
            # Prepare notification data
            notification_data = {
                'type': 'service_request',
                'request_id': str(service_request.id),
                'service_type': service_request.get_service_type_display(),
                'customer_name': service_request.customer.get_full_name() or service_request.customer.username,
                'pickup_address': service_request.pickup_address,
                'pickup_lat': float(service_request.pickup_latitude),
                'pickup_lng': float(service_request.pickup_longitude),
                'dropoff_address': service_request.dropoff_address,
                'distance_km': float(service_request.estimated_distance_km),
                'eta_minutes': vehicle_data['eta_minutes'],
                'vehicle_distance_km': vehicle_data['distance_km'],
                'fare_estimate': float(service_request.fare_estimate),
                'passenger_count': service_request.number_of_passengers,
                'load_weight_kg': float(service_request.load_weight_kg),
                'load_description': service_request.load_description,
                'special_instructions': service_request.special_instructions,
                'vehicle_type': vehicle.vehicle_type.name,
                'vehicle_category': vehicle.vehicle_type.category,
                'timeout_seconds': 30,
                'sent_at': datetime.now().isoformat()
            }
            
            # Send notification
            success = EnhancedNotificationService.send_to_driver(
                vehicle.owner.id,
                'service_request',
                notification_data
            )
            
            if success:
                notifications_sent.append({
                    'driver_id': vehicle.owner.id,
                    'vehicle_id': vehicle.id,
                    'vehicle_type': vehicle.vehicle_type.name
                })
        
        return notifications_sent
    
    @staticmethod
    def send_to_driver(driver_id, event, data):
        """Send notification to a driver"""
        try:
            channel = f"private-driver-{driver_id}"
            pusher_client.trigger(channel, event, data)
            return True
        except Exception as e:
            print(f"Error sending to driver {driver_id}: {e}")
            return False
    
    @staticmethod
    def send_to_customer(customer_id, event, data):
        """Send notification to a customer"""
        try:
            channel = f"private-customer-{customer_id}"
            pusher_client.trigger(channel, event, data)
            return True
        except Exception as e:
            print(f"Error sending to customer {customer_id}: {e}")
            return False
    
    @staticmethod
    def cancel_other_requests(request_id, accepted_driver_id):
        """Cancel all other pending requests for a service"""
        # Get all other drivers who received this request
        # In a real system, you'd track which drivers received the request
        # For now, we'll send cancellation to all nearby drivers
        
        try:
            request = ServiceRequest.objects.get(id=request_id)
            
            # Get nearby vehicles again
            nearby_vehicles = EnhancedLocationService.find_suitable_vehicles_for_request(request)
            
            for vehicle_data in nearby_vehicles:
                if vehicle_data['vehicle'].owner.id != accepted_driver_id:
                    EnhancedNotificationService.send_to_driver(
                        vehicle_data['vehicle'].owner.id,
                        'request_cancelled',
                        {
                            'request_id': str(request_id),
                            'message': 'Service request accepted by another provider',
                            'cancelled_at': datetime.now().isoformat()
                        }
                    )
        except Exception as e:
            print(f"Error cancelling other requests: {e}")



class VehicleService:
    """Service for vehicle operations"""
    
    @staticmethod
    def update_vehicle_location(vehicle_id, lat, lng, heading=None, speed=None):
        """Update vehicle's current location"""
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
            vehicle.current_latitude = lat
            vehicle.current_longitude = lng
            vehicle.last_location_update = timezone.now()
            
            if heading:
                # Store heading if provided
                pass
            
            vehicle.save()
            return True, "Location updated"
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def get_vehicle_stats(driver_id):
        """Get statistics for a driver's vehicles"""
        vehicles = Vehicle.objects.filter(owner_id=driver_id)
        
        stats = {
            'total_vehicles': vehicles.count(),
            'available_vehicles': vehicles.filter(is_available=True, current_status='available').count(),
            'on_ride_vehicles': vehicles.filter(current_status='on_ride').count(),
            'by_category': {}
        }
        
        # Group by vehicle category
        for vehicle in vehicles:
            category = vehicle.vehicle_type.category
            if category not in stats['by_category']:
                stats['by_category'][category] = {
                    'count': 0,
                    'available': 0
                }
            stats['by_category'][category]['count'] += 1
            if vehicle.is_available and vehicle.current_status == 'available':
                stats['by_category'][category]['available'] += 1
        
        return stats
    
    @staticmethod
    def get_available_vehicle_types():
        """Get all active vehicle types grouped by category"""
        vehicle_types = VehicleType.objects.filter(is_active=True)
        
        grouped = {}
        for vt in vehicle_types:
            if vt.category not in grouped:
                grouped[vt.category] = []
            
            # Count available vehicles of this type
            available_count = Vehicle.objects.filter(
                vehicle_type=vt,
                is_available=True,
                current_status='available'
            ).count()
            
            grouped[vt.category].append({
                'id': vt.id,
                'name': vt.name,
                'icon': vt.icon,
                'description': vt.description,
                'base_fare': float(vt.base_fare),
                'per_km_rate': float(vt.per_km_rate),
                'per_minute_rate': float(vt.per_minute_rate),
                'max_passengers': vt.max_passengers,
                'max_weight_kg': vt.max_weight_kg,
                'available_count': available_count,
                'estimated_wait_time': VehicleService.calculate_wait_time(vt.category)
            })
        
        return grouped
    
    @staticmethod
    def calculate_wait_time(vehicle_category):
        """Calculate estimated wait time for a vehicle category"""
        # This is a simplified calculation
        wait_times = {
            'bike': 3,      # 3 minutes average wait
            'car': 5,       # 5 minutes average wait
            'auto': 4,      # 4 minutes average wait
            'van': 8,       # 8 minutes average wait
            'loader': 10,   # 10 minutes average wait
            'truck': 12,    # 12 minutes average wait
            'luxury': 15,   # 15 minutes average wait
        }
        return wait_times.get(vehicle_category, 10)