from django.contrib import admin
from . import models
from django.utils.html import format_html
from django.urls import reverse

# Register your models here.
@admin.register(models.Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ['popup_id' , 'name', 'email', 'phone', 'message', 'status_badge' , 'created_at']
    list_filter = ['status', 'created_at']
    def popup_id(self, obj):
        url = reverse('inquiry:get-inquiry', args=[obj.id])
        return format_html('<a href="#" onclick="showInquiryPopup(event, \'{}\')">{}</a>', url, obj.id)
    popup_id.short_description = 'ID'
    
    def status_badge(self, obj):
        if obj.status == 1:
            return format_html('<span class="badge rounded-pill bg-success">Unread</span>')
        else:
            return format_html('<span class="badge rounded-pill bg-warning">Read</span>')
    status_badge.short_description = 'Status'
    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False