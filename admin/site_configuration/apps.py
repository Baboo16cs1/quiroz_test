from django.apps import AppConfig


class SiteConfigurationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'admin.site_configuration'
    
    verbose_name = "Site Configuration"
