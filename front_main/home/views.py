from django.shortcuts import render
from django.http import HttpResponse
from django.core.mail import send_mail
from decouple import config
from front_main.ecom.models import Product
from django.template.loader import render_to_string
from django.template.loader import get_template
from django.core.mail import EmailMultiAlternatives
import datetime
from django.template import TemplateDoesNotExist
from .serializers import ProductSerializer
from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAdminUser
# Create your views here.
def index(request):
    data = {}
    data = {
        'meta_dat': {
            'title': "Home",
            'keywords': "Home",
            'description': "Lorem Lorem Lorem Lorem",
        },
    }
    data['products'] = Product.objects.filter(status=True)
    data['categories'] = Product.objects.filter(status=True)
    return render(request, 'front_main/home/index.html', data)

def about(request):
    data = {}
    data = {
        'meta_dat': {
            'title': "About US",
            'keywords': "Abiut US",
            'description': "Lorem Lorem Lorem Lorem",
        },
    }
    
    return render(request, 'front_main/home/about.html',data)

def contact(request):
    data = {}
    data = {
            'meta_dat': {
                'title': "Conatct Us",
                'keywords': "Conatct Us",
                'description': "-",
            },
        }
    return render(request, 'front_main/home/contact.html',data)

def cart(request):
    return render(request, 'front_main/home/cart.html')

def checkout(request):
    data = {}
    data = {
            'meta_dat': {
                'title': "Cart",
                'keywords': "Cart",
                'description': "-",
            },
        }
    return render(request, 'front_main/home/checkout.html',data)

def product_details(request):
    data = {}
    data = {
            'meta_dat': {
                'title': "Product Details",
                'keywords': "Product Details",
                'description': "-",
            },
        }
    return render(request, 'front_main/home/product-detail.html',data)

def shop(request):
    data = {}
    data = {
            'meta_dat': {
                'title': "Product",
                'keywords': "Product",
                'description': "-",
            },
        }
    return render(request, 'front_main/home/shop.html',data)

def deals(request):
    data = {}
    data = {
            'meta_dat': {
                'title': "Deals",
                'keywords': "Deals",
                'description': "-",
            },
        }
    return render(request, 'front_main/home/deals.html',data)

def test_email(request):
    try:
        template = get_template('email/test_email.html')
        html_content = template.render({'year': datetime.date.today().year})

        subject = "Test Email from Django"
        from_email = config('DEFAULT_FROM_EMAIL')
        to_email = ["mark.developer50@gmail.com"]
        plain_text_body = "This is a test email sent from your Django application."

        msg = EmailMultiAlternatives(
            subject=subject,
            body=plain_text_body,
            from_email=from_email,
            to=to_email,
            headers={"Reply-To": from_email},
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()

        return HttpResponse('Email sent successfully!')

    except TemplateDoesNotExist:
        return HttpResponse('Error: The email template could not be found.', status=500)
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return HttpResponse(f'Error sending email: {str(e)}', status=500) 
    
class ProductViewSet(viewsets.ModelViewSet):
    """
        PRODUCT RELATED API VIEWSET
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    # PERMISSIONS CAN BE SET HERE IN ACCORDANCE WITH THE REQUIREMENTS
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAdminUser()]