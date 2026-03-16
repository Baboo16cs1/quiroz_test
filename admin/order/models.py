from tokenize import blank_re
from django.db import models
from userauth.models import User
from front_main.ecom.models import Product
from django.utils import timezone
from decimal import Decimal
from django.db.models import Sum

class Order(models.Model):
    STATUS_CHOICES = [
        (0, 'InActive'),
        (1, 'Active'),
    ]

    PAYMENT_STATUS = [
        ('0', 'Pending'),
        ('1', 'Paid'),
        ('2', 'Failed'),
        ('3', 'Refunded'),
        ('4', 'Cancelled'),
        ('5', 'Declined'),
        ('6', 'Shipment Placed'),
    ]

    client = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, help_text="User who placed this order.")
    # product = models.ForeignKey(Product, on_delete=models.PROTECT, help_text="Product included in this order.")
    order_number = models.CharField(max_length=255)
    order_name = models.CharField(max_length=255,null=True, blank=True, help_text="Full name of the client placing the order.")
    order_phone = models.CharField(max_length=50, null=True, blank=True, help_text="client phone number for delivery contact.")
    order_email = models.EmailField(null=True, blank=True, help_text="client email address for communication and updates.")
    order_notes = models.TextField(blank=True, null=True, help_text="Additional notes or comments related to the order.")

    order_billing_address = models.CharField(max_length=255, help_text="City for the billing address.")
    order_billing_city = models.CharField(max_length=50, help_text="City for the billing address.")
    order_billing_state = models.CharField(max_length=50, help_text="State/region for the billing address.")
    order_billing_phone = models.CharField(max_length=50, help_text="client phone number linked with the billing information.")
    order_billing_email = models.CharField(max_length=50, help_text="Billing email address for order and receipts.")
    
    order_shipping_address = models.CharField(max_length=255, help_text="Address where the order will be delivered.")
    order_shipping_city = models.CharField(max_length=50, help_text="City for the shipping address.")
    order_shipping_state = models.CharField(max_length=50, help_text="State/region for the shipping address.")
    order_shipping_email = models.EmailField(null=True, blank=True, help_text="Email address used for shipment updates.")
    
    due_date = models.DateField(blank=True, null=True)
    order_subtotal = models.DecimalField(null=True, blank=True, max_digits=12, decimal_places=2, default=0, help_text="Total amount before tax.")
    order_tax = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, help_text="Tax amount applied to the subtotal.")
    order_total = models.DecimalField(null=True, blank=True, max_digits=12, decimal_places=2, help_text="Final total amount payable including tax.")

    order_status = models.IntegerField(choices=STATUS_CHOICES, default=0)
    order_payment_status = models.CharField(max_length=50, choices=PAYMENT_STATUS, default='0')

    order_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-order_date',)
    
    def _generate_order_number(self):
        now = timezone.now()
        # e.g. "2025"
        year = now.strftime("%Y")
         # e.g. "11"
        month = now.strftime("%m")
         # used in final number (YYYYMM)
        prefix = f"{year}{month}"

        last_order = Order.objects.filter(order_number__startswith=year).order_by('-order_number').first()

        if last_order and last_order.order_number:
            try:
                last_seq_str = last_order.order_number[6:]
                last_seq = int(last_seq_str)
                new_seq = last_seq + 1
            except (ValueError, IndexError):
                new_seq = 1001
        else:
            new_seq = 1001

        return f"{prefix}{new_seq}"

    def _update_totals(self):
        if self.pk: 
            
            subtotal_result = self.items.aggregate(total_sum=Sum(models.F('product__price') * models.F('quantity')))
            subtotal = subtotal_result['total_sum'] or Decimal('0.00')
            tax = self.order_tax or Decimal('0.00')
            total = subtotal + tax

            updated = False

            if self.order_subtotal != subtotal:
                self.order_subtotal = subtotal
                updated = True
            if self.order_total != total:
                self.order_total = total
                updated = True

            if updated:
                super(Order, self).save(update_fields=['order_subtotal', 'order_total'])

    def save(self, *args, **kwargs):
        # Auto-fill client details when client is selected
        if self.client_id:
            # Get the User object
            user = User.objects.get(id=self.client_id)
            
            # Auto-fill order_name
            if user.first_name and user.last_name:
                self.order_name = f"{user.first_name} {user.last_name}"
            elif user.first_name:
                self.order_name = user.first_name
            elif user.last_name:
                self.order_name = user.last_name
            # Agar koi name nahi hai to empty rahega
            
            # Auto-fill order_phone from profile
            try:
                if hasattr(user, 'profile') and user.profile.phone:
                    self.order_phone = user.profile.phone
            except:
                pass  # Phone nahi mila to koi issue nahi
            
            # Auto-fill order_email
            self.order_email = user.email

        # Generate order number for new instances
        if not self.order_number:
            self.order_number = self._generate_order_number()

        super().save(*args, **kwargs)
        self._update_totals()


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', help_text="Order to which this item belongs.")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, help_text="Product included in this order.")
    item_name = models.CharField(max_length=255, help_text="Name of the product/item.")
    quantity = models.PositiveIntegerField(default=1, help_text="Number of units ordered.")

    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if self.order_id:
            self.order._update_totals()

    def delete(self, *args, **kwargs):
        order = self.order
        super().delete(*args, **kwargs)
        if order.pk:
            order._update_totals()

    def __str__(self):
        return f"{self.item_name} x {self.quantity}"
