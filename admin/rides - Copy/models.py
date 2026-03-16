from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
import json
from django.contrib.auth import get_user_model
User = get_user_model()

class VehicleType(models.Model):
    """Predefined vehicle types with pricing"""
    VEHICLE_CATEGORIES = [
        ('bike', 'Bike/Motorcycle'),
        ('car', 'Car'),
        ('loader', 'Loader/Transport'),
        ('truck', 'Truck'),
        ('luxury', 'Luxury'),
        ('van', 'Van'),
        ('auto', 'Auto Rickshaw'),
    ]
    
    name = models.CharField(max_length=50)
    category = models.CharField(max_length=20, choices=VEHICLE_CATEGORIES)
    icon = models.CharField(max_length=50, default='fas fa-car')  # FontAwesome icon
    description = models.TextField(blank=True)
    
    # Pricing
    base_fare = models.DecimalField(max_digits=8, decimal_places=2)
    per_km_rate = models.DecimalField(max_digits=8, decimal_places=2)
    per_minute_rate = models.DecimalField(max_digits=8, decimal_places=2)
    minimum_fare = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    surge_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.0)
    
    # Capacity
    max_passengers = models.IntegerField(default=1)
    max_weight_kg = models.IntegerField(default=0)  # For loaders/trucks
    max_volume_cubic_m = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Dimensions (for loaders)
    length_m = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    width_m = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    height_m = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['category', 'base_fare']
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


    
class Vehicle(models.Model):
    """Enhanced vehicle model with type reference"""
    owner = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'driver'})
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.PROTECT)
    
    # Basic details
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.IntegerField()
    color = models.CharField(max_length=30)
    license_plate = models.CharField(max_length=20, unique=True)
    
    # Additional details
    registration_number = models.CharField(max_length=50, blank=True)
    registration_expiry = models.DateField(null=True, blank=True)
    insurance_number = models.CharField(max_length=100, blank=True)
    insurance_expiry = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    current_status = models.CharField(max_length=20, choices=[
        ('available', 'Available'),
        ('on_ride', 'On Ride'),
        ('maintenance', 'Maintenance'),
        ('offline', 'Offline'),
    ], default='available')
    
    # Current location
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)
    
    # Capacity details (override vehicle type if needed)
    current_passengers = models.IntegerField(default=0)
    current_load_kg = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    # Rating
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    total_rides = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.year} {self.make} {self.model} - {self.license_plate}"
    
    @property
    def can_carry_passengers(self):
        return self.vehicle_type.max_passengers > 0
    
    @property
    def can_carry_load(self):
        return self.vehicle_type.max_weight_kg > 0
    
    @property
    def available_capacity(self):
        return self.vehicle_type.max_passengers - self.current_passengers
    
    @property
    def available_weight_capacity(self):
        return self.vehicle_type.max_weight_kg - float(self.current_load_kg)
    
    @property
    def is_online(self):
        return (self.is_active and self.is_available and 
                self.current_status == 'available' and
                self.current_latitude is not None and
                self.current_longitude is not None)



class ServiceRequest(models.Model):
    """Enhanced ride/service request with multiple vehicle types"""
    SERVICE_TYPES = [
        ('ride_hailing', 'Ride Hailing'),
        ('package_delivery', 'Package Delivery'),
        ('goods_transport', 'Goods Transport'),
        ('furniture_move', 'Furniture Moving'),
        ('vehicle_rental', 'Vehicle Rental'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(User, on_delete=models.CASCADE,limit_choices_to={'user_type': 'customer'})
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPES, default='ride_hailing')
    
    # Requested vehicle types
    requested_vehicle_types = models.ManyToManyField(VehicleType, blank=True)
    preferred_vehicle_category = models.CharField(max_length=20, choices=VehicleType.VEHICLE_CATEGORIES, 
                                                 null=True, blank=True)
    
    # Passenger/load details
    number_of_passengers = models.IntegerField(default=1)
    has_luggage = models.BooleanField(default=False)
    luggage_pieces = models.IntegerField(default=0)
    
    # For goods transport
    load_weight_kg = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    load_dimensions = models.CharField(max_length=100, blank=True)  # "LxWxH in cm"
    load_description = models.TextField(blank=True)
    requires_loading_help = models.BooleanField(default=False)
    requires_unloading_help = models.BooleanField(default=False)
    
    # Location details
    pickup_address = models.TextField()
    pickup_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    pickup_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    dropoff_address = models.TextField()
    dropoff_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    dropoff_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Multiple stops support
    has_multiple_stops = models.BooleanField(default=False)
    stop_addresses = models.JSONField(default=list, blank=True)  # List of stop locations
    stop_coordinates = models.JSONField(default=list, blank=True)  # List of [lat, lng]
    
    # Pricing
    estimated_distance_km = models.DecimalField(max_digits=6, decimal_places=2)
    estimated_duration_minutes = models.IntegerField()
    fare_estimate = models.DecimalField(max_digits=10, decimal_places=2)
    final_fare = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Status
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('searching', 'Searching for Service Providers'),
        ('accepted', 'Accepted'),
        ('arrived', 'Provider Arrived'),
        ('started', 'Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_providers', 'No Providers Available'),
    ]
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True)
    assigned_driver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,related_name='driver_rides_assigned')
    
    # Timing
    requested_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    arrived_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    # Special requests
    special_instructions = models.TextField(blank=True)
    payment_method = models.CharField(max_length=20, choices=[
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
        ('wallet', 'Wallet'),
        ('upi', 'UPI'),
    ], default='cash')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"{self.get_service_type_display()} - {self.get_status_display()}"
    
    @property
    def needs_passenger_vehicle(self):
        return self.service_type == 'ride_hailing'
    
    @property
    def needs_goods_vehicle(self):
        return self.service_type in ['goods_transport', 'package_delivery', 'furniture_move']
    
    @property
    def suitable_vehicle_categories(self):
        """Determine which vehicle categories are suitable for this request"""
        if self.needs_passenger_vehicle:
            return ['bike', 'car', 'auto']
        elif self.needs_goods_vehicle:
            if self.load_weight_kg > 500:  # Heavy load
                return ['truck', 'loader']
            elif self.load_weight_kg > 100:  # Medium load
                return ['van', 'loader']
            else:  # Light load
                return ['bike', 'car', 'auto']
        return []

class DriverServicePreference(models.Model):
    """What services/vehicle types a driver prefers to provide"""
    driver = models.ForeignKey(User, on_delete=models.CASCADE, 
                              limit_choices_to={'user_type': 'driver'})
    vehicle_types = models.ManyToManyField(VehicleType)
    service_types = models.CharField(max_length=200, blank=True)  # Comma-separated list
    
    # Operating hours
    is_24_hours = models.BooleanField(default=False)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    
    # Service radius
    service_radius_km = models.DecimalField(max_digits=5, decimal_places=2, default=10)
    
    # Pricing preference
    accepts_surge_pricing = models.BooleanField(default=True)
    minimum_acceptance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=80)  # Percentage
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.driver.username}'s Preferences"
class DriverLocation(models.Model):
    driver = models.OneToOneField(User, on_delete=models.CASCADE, 
                                  limit_choices_to={'user_type': 'driver'})
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    heading = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # 0-360 degrees
    speed = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # km/h
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # meters
    is_online = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['is_online']),
        ]
    
    def __str__(self):
        return f"{self.driver.username} - {self.latitude}, {self.longitude}"

class Ride(models.Model):
    STATUS_CHOICES = [
        ('requested', 'Requested'),
        ('searching', 'Searching Drivers'),
        ('accepted', 'Accepted'),
        ('arrived', 'Driver Arrived'),
        ('started', 'Started'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_drivers', 'No Drivers Available'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    SERVICE_TYPES = [
        ('ride_hailing', 'Ride Hailing'),
        ('vehicle_rental', 'Vehicle Rental'),
        ('hauling', 'Hauling'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="customer_rides", null=True, blank=True
        
    )
    driver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="driver_rides",
         null=True, blank=True
    )
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True)
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPES, default='ride_hailing')
    
    # Location details
    pickup_address = models.TextField()
    pickup_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    pickup_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    dropoff_address = models.TextField()
    dropoff_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    dropoff_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Pricing
    base_fare = models.DecimalField(max_digits=8, decimal_places=2)
    distance_fare = models.DecimalField(max_digits=8, decimal_places=2)
    time_fare = models.DecimalField(max_digits=8, decimal_places=2)
    surge_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.0)
    total_fare = models.DecimalField(max_digits=10, decimal_places=2)
    platform_commission = models.DecimalField(max_digits=8, decimal_places=2)
    driver_earnings = models.DecimalField(max_digits=8, decimal_places=2)
    
    # Distance & Time
    distance_km = models.DecimalField(max_digits=6, decimal_places=2)
    estimated_duration_minutes = models.IntegerField()
    actual_duration_minutes = models.IntegerField(null=True, blank=True)
    
    # Status & Timing
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    requested_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    arrived_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-requested_at']
        indexes = [
            models.Index(fields=['customer', 'status']),
            models.Index(fields=['driver', 'status']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"Ride {self.id} - {self.get_status_display()}"
    
    @property
    def is_active(self):
        return self.status in ['requested', 'searching', 'accepted', 'arrived', 'started']
    
    @property
    def duration(self):
        if self.completed_at and self.started_at:
            return (self.completed_at - self.started_at).total_seconds() / 60
        return None

class RideRequest(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE)
    driver = models.ForeignKey(User, on_delete=models.CASCADE, 
                              limit_choices_to={'user_type': 'driver'})
    status = models.CharField(max_length=20, choices=[
        ('sent', 'Sent'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], default='sent')
    sent_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        unique_together = ['ride', 'driver']
        ordering = ['sent_at']
    
    def __str__(self):
        return f"Request {self.id} - {self.get_status_display()}"

class RideTracking(models.Model):
    ride = models.OneToOneField(Ride, on_delete=models.CASCADE)
    driver_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    driver_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    route_polyline = models.TextField(blank=True)  # Google Maps polyline
    estimated_arrival_time = models.DateTimeField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Tracking for {self.ride.id}"

class Rating(models.Model):
    ride = models.OneToOneField(Ride, on_delete=models.CASCADE)
    customer_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True
    )
    driver_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True
    )
    customer_comment = models.TextField(blank=True)
    driver_comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Rating for {self.ride.id}"

class Payment(models.Model):
    ride = models.OneToOneField(Ride, on_delete=models.CASCADE)
    payment_id = models.CharField(max_length=100, unique=True)
    payment_method = models.CharField(max_length=50, choices=[
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('wallet', 'Wallet'),
        ('cash', 'Cash'),
    ])
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ])
    transaction_data = models.JSONField(default=dict)  # Store gateway response
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Payment {self.payment_id}"
    


    