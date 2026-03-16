from django.urls import path, include
from front_main.home import views
from rest_framework import routers

app_name = 'home'

router = routers.DefaultRouter()
router.register(r'products', views.ProductViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('cart/', views.cart, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('product-details/', views.product_details, name='product_details'),
    path('shop/', views.shop, name='shop'),
    path('deals/', views.deals, name='deals'),
    path('test_email/',views.test_email,name='test_email'),
]