from django.apps import apps
from django.db import OperationalError
def get_site_configuration():
    try:
        params = {}
        SiteConfiguration = apps.get_model('site_configuration', 'SiteConfiguration')  # Lazy import
        site_config = SiteConfiguration.objects.first()
        if site_config:
            for field in site_config._meta.get_fields():
                if not field.is_relation:  # To avoid relational fields
                    field_name = field.name
                    field_value = getattr(site_config, field_name, None)
                    params[field_name] = field_value
        return params
    except OperationalError:
        return {}