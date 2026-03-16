from django.shortcuts import render
from front_main.ecom.models import Product
from django.http import JsonResponse
from decimal import Decimal
from django.conf import settings

def add_to_cart(request):
    cart = Cart(request)
    product = Product.objects.get(id=request.POST.get('product_id'))
    try:
        cart.add(product)
        json_param ={'status':True, 'message':'Product added to cart successfully.'}
    except Exception as e:
        json_param ={'status':False, 'message': str(e)}
    return JsonResponse(json_param)

def remove_from_cart(request):
    cart = Cart(request)
    product = Product.objects.get(id=request.POST.get('product_id'))
    cart.remove(product)
    json_param ={'status':True, 'message':'Product removed from cart successfully.'}
    return JsonResponse(json_param)

def update_cart(request):
    cart = Cart(request)
    product = Product.objects.get(id=request.POST.get('product_id'))
    try:
        if request.POST.get('quantity') == '0':
            cart.remove(product)
            json_param ={'status':True, 'message':'Product quantity updated successfully.'}
        else:
            cart.add(product, quantity=request.POST.get('quantity'), override_quantity=True)
            json_param ={'status':True, 'message':'Product quantity updated successfully.'}
    except Exception as e:
        json_param ={'status':False, 'message': str(e)}
    return JsonResponse(json_param)

class Cart:
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get(settings.CART_SESSION_ID, {})
        if not self.cart:
            self.cart = self.session[settings.CART_SESSION_ID] = {}

    def add(self, product, quantity=1, override_quantity=False):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'id': product_id, 'name': product.name, 'image':product.product_image.url, 'quantity': 0, 'price': str(product.price)}
        if override_quantity:
            self.cart[product_id]['quantity'] = int(quantity)
        else:
            self.cart[product_id]['quantity'] += int(quantity)
        self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self):
        self.session.pop(settings.CART_SESSION_ID, None)
        self.save()

    def save(self):
        self.session['cart_total_price'] = str(self.get_total_price())
        self.session['cart_total_quantity'] = self.get_total_quantity()
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        for product in products:
            item = self.cart[str(product.id)]
            item['total_price'] = str(Decimal(item['price']) * item['quantity'])
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def get_total_quantity(self):
        return len(self.cart)
        # return sum(item['quantity'] for item in self.cart.values())
