from django.contrib import admin
from .models import VehicleType, Vehicle, ServiceRequest, DriverServicePreference,Ride,RideRequest


@admin.register(VehicleType)
class VehicleTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'base_fare', 'per_km_rate', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'description')

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('license_plate', 'make', 'model', 'vehicle_type', 'owner', 'current_status', 'is_available')
    list_filter = ('vehicle_type', 'current_status', 'is_active', 'is_available')
    search_fields = ('license_plate', 'make', 'model', 'owner__username')
    raw_id_fields = ('owner', 'vehicle_type')

@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'service_type', 'status', 'requested_at', 'assigned_vehicle')
    list_filter = ('service_type', 'status', 'requested_at')
    search_fields = ('customer__username', 'pickup_address', 'dropoff_address')
    raw_id_fields = ('customer', 'assigned_driver', 'assigned_vehicle')

@admin.register(DriverServicePreference)
class DriverServicePreferenceAdmin(admin.ModelAdmin):
    list_display = ('driver', 'service_radius_km', 'is_24_hours')
    filter_horizontal = ('vehicle_types',)
    raw_id_fields = ('driver',)


@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'driver', 'status', 'requested_at', 'accepted_at', 'arrived_at', 'started_at', 'completed_at')
    list_filter = ('status', 'requested_at', 'accepted_at', 'arrived_at', 'started_at', 'completed_at')
    search_fields = ('customer__username', 'driver__username')
    raw_id_fields = ('customer', 'driver')
    readonly_fields = ('id', 'customer', 'driver', 'status', 'requested_at', 'accepted_at', 'arrived_at', 'started_at', 'completed_at')
@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'ride', 'driver', 'status', 'sent_at', 'responded_at')
    list_filter = ('status', 'sent_at', 'responded_at')
    search_fields = ('ride__id', 'driver__username')
    raw_id_fields = ('ride', 'driver')
    readonly_fields = ('id', 'ride', 'driver', 'status', 'sent_at', 'responded_at')
