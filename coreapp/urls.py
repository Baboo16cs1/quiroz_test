"""
URL configuration for ecom project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static
from debug_toolbar.toolbar import debug_toolbar_urls
from django.views.generic import TemplateView
from admin.order.views import order_invoice_pdf_view


from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
schema_view = get_schema_view(
    openapi.Info(
        title="BoilerPlate",
        default_version='v1',
        description="BoilerPlate API Documentation",
        contact=openapi.Contact(email="mark.developer50@gmail.com"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [    
    # SWAGGER URL
    path('swagger<format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # CEKEDITOR URL
    path("ckeditor5/", include('django_ckeditor_5.urls')),
    
    # ADMIN URLS
    ### KEEP SITE_CONFIGURATION URLS AT THE TOP OF ADMIN URLS TO OVER DEFAULT LOGIN/DASHBOARD PAGES
    path('',include('admin.site_configuration.urls')),  
    
    path('admin/', admin.site.urls),    
    path('inquiry/', include('admin.inquiry.urls', namespace='inquiry')),
    path('rides/', include('admin.rides.urls', namespace='rides')),
    # path('', include('admin_dashboard.cms.urls')),
    
    # FRONTEND URLS
    path('', include('front_main.home.urls')),
    path('', include('front_main.ecom.urls')),
    path('portal/order/<int:pk>/invoice/', order_invoice_pdf_view, name='admin_order_invoice'),

    #FRONT DASHBOARD URLS
    path('',include('front_dashboard.dashboard.urls')),
    #CHAT RELATED URLS
    # path('',include('front_dashboard.chat.urls')),
    
    # USERAUTH URLS
    path('',include('userauth.urls')),
    
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain")),

] + debug_toolbar_urls()

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_URL)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)