from django.contrib import admin
from django.utils.safestring import mark_safe
from django.urls import reverse
from .models import Order, OrderItem
from decimal import Decimal
from django.utils.html import format_html

class OrderItemInline(admin.StackedInline):
    model = OrderItem
    extra = 0
    # readonly_fields = ('amount',)
    fields = ('item_name', 'product', 'quantity')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'order_number', 'client', 'order_total', 'order_date', 'order_payment_status_badge', 'order_status_badge', 'download_invoice_link')
    search_fields = ('order_number', 'client__email', 'order_name', 'order_email',)
    list_filter = ('order_status', 'order_payment_status', 'order_date')
    inlines = [OrderItemInline]

    fieldsets = (
        ("Order Details", {
            "fields": ("order_number", "client", "order_name", "order_phone", "order_email", "order_notes", "order_status", "order_payment_status", "order_date", "updated_at",),
        }),

        ("Billing Information", {
            "fields": ("order_billing_address", "order_billing_city", "order_billing_state", "order_billing_phone", "order_billing_email",
            ),
            "classes": ("collapse",)
        }),

        ("Shipping Information", {
            "fields": ("order_shipping_address", "order_shipping_city", "order_shipping_state","order_shipping_email",
            ),
            "classes": ("collapse",)
        }),

        ("Amount Summary", {
            "fields": ("order_subtotal", "order_tax", "order_total","due_date",),
        }),
    )

    readonly_fields = ("order_number", "order_date", "updated_at", "order_subtotal", "order_total",)

    

    def order_status_badge(self, obj):
        if obj.order_status == 1:
            return format_html('<span class="badge rounded-pill bg-success">Active</span>')
        return format_html('<span class="badge rounded-pill bg-danger">Inactive</span>')
    order_status_badge.short_description = "Status"

    PAYMENT_BADGE = {
        '0': ('Pending', 'bg-warning'),
        '1': ('Paid', 'bg-success'),
        '2': ('Failed', 'bg-danger'),
        '3': ('Refunded', 'bg-info'),
        '4': ('Cancelled', 'bg-danger'),
        '5': ('Declined', 'bg-danger'),
        '6': ('Shipment Placed', 'bg-primary'),
    }
    def order_payment_status_badge(self, obj):
        label, color = self.PAYMENT_BADGE.get(obj.order_payment_status, ('Unknown', 'bg-dark'))
        return format_html(f'<span class="badge rounded-pill {color}">{label}</span>')
    order_payment_status_badge.short_description = "Payment Status"



    def download_invoice_link(self, obj):
        url = reverse('admin_order_invoice', args=[obj.pk])
        return mark_safe(f'''
        <a href="{url}" target="_blank" rel="noopener noreferrer"
           style="
                display: inline-block;
                padding: 6px 12px;
                background-color: #887ef3;
                color: white;
                text-decoration: none;
                border-radius: 4px;
                font-weight: bold;
                font-size: 13px;
           ">
           Download
        </a>
    ''')
    download_invoice_link.short_description = "Order Receipts"

    # Auto update subtotal & total when saving items
    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        order = form.instance

        subtotal = order.order_subtotal or Decimal('0')
        tax = order.order_tax if order.order_tax is not None else Decimal('0')

        # Ensure tax is Decimal type
        if not isinstance(tax, Decimal):
            tax = Decimal(str(tax))

        total = subtotal + tax

        if order.order_total != total:
            order.order_total = total
            order.save(update_fields=['order_total'])