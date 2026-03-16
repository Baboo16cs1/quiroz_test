from django.urls import path
from . import views
from django.contrib import admin
from admin.site_configuration.views import custom_admin_dashboard

app_name = 'site_configuration'

# OVERRIDE ADMIN LOGIN VIEW
admin.site.login = views.CustomAdminLoginView.as_view()
admin.site.index = custom_admin_dashboard

urlpatterns = [
    
]