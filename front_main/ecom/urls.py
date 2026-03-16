from django.urls import path
from front_main.ecom import views

app_name = 'ecom'

urlpatterns = [
    path('add_to_cart', views.add_to_cart, name='add_to_cart'),
    path('remove_from_cart', views.remove_from_cart, name='remove_from_cart'),
    path('update_cart',views.update_cart,name='update_cart'),
]