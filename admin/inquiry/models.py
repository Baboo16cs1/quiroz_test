from django.db import models

# Create your models here.
class Inquiry(models.Model):
    STATUS_CHOICES = [
        (0, 'Read'),
        (1, 'Unread'),
    ]
    name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(null=False)
    phone = models.CharField(null=False, max_length=18)
    venue = models.CharField(max_length=100, blank=True)
    message = models.TextField(blank=True)
    status = models.IntegerField(choices=STATUS_CHOICES, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Inquiry'
        verbose_name_plural = 'Inquiries'