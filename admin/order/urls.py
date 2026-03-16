from django.urls import path
from .views import order_invoice_pdf_view

app_name = 'order'

urlpatterns = [
    path('admin/order/<int:pk>/invoice/', order_invoice_pdf_view, name='admin_order_invoice'),
]