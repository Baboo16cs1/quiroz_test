from django.contrib import admin
from . import models

@admin.register(models.Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id','name', 'category', 'price', 'date_updated', 'status']
    list_filter = ['category', 'status']
    search_fields = ['name', 'category__name']
@admin.register(models.Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id','name', 'parent', 'date_updated', 'status']