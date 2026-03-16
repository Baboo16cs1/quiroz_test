from django.shortcuts import get_object_or_404, render
from django.contrib.admin.views.decorators import staff_member_required
from .models import Order

@staff_member_required
def order_invoice_pdf_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
    items = order.items.all().order_by('id')
    
    context = {
        'order': order,
        'items': items,
    }
    return render(request, 'admin/order/pdf-order-invoice.html', context)