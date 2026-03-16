from utils.helper import get_site_configuration
from front_main.ecom.views import Cart

def site_configuration(request):
    return {
        'site_config': get_site_configuration()
    }
    
def cart_context(request):
    cart = Cart(request)
    return {
        'cart': cart,
        'cart_total_price': cart.get_total_price(),
        'cart_total_quantity': cart.get_total_quantity(),
    }

def current_url_name(request):
    return {
        'current_url': request.resolver_match.url_name if request.resolver_match else ''
    }

# CHAT APP PUSHER CONTEXT - UNCOMMENT TO USE CHAT APP
# def pusher_keys(request):
#     from decouple import config
#     return {
#         'pusher_app_key': config('PUSHER_KEY'),
#         'pusher_cluster': config('PUSHER_CLUSTER')
#     }