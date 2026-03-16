from django.contrib import admin
from decouple import config
from . import models

ENVIRONMENT = config('ENVIRONMENT')
# Register your models here.
@admin.register(models.SiteConfiguration)
class SiteConfigurationAdmin(admin.ModelAdmin):
    pass
    
    if ENVIRONMENT != 'local':
        def has_add_permission(self, request):
            return False
        
        def has_delete_permission(self, request, obj=None):
            return False