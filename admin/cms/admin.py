from django.contrib import admin
from decouple import config
from .models import Page, CMSComponent

ENVIRONMENT = config('ENVIRONMENT')

class CMSComponentInline(admin.StackedInline):
    model = CMSComponent
    extra = 0
    if ENVIRONMENT != 'local':
        def has_add_permission(self, request, obj=None):
            return False
        
        def has_delete_permission(self, request, obj=None):
            return False
@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'created_at', 'updated_at')
    search_fields = ('title', 'slug')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [CMSComponentInline]
    if ENVIRONMENT != 'local':
        def has_add_permission(self, request, obj=None):
            return False
        
        def has_delete_permission(self, request, obj=None):
            return False
# @admin.register(CMSComponent)
# class CMSComponentAdmin(admin.ModelAdmin):
#     list_display = ('page', 'type', 'detail', 'order')
#     list_filter = ('page__title',)
#     # search_fields = ('page__title',)
#     ordering = ('page', 'order')
    
#     if ENVIRONMENT != 'local':
#         def has_add_permission(self, request):
#             return False
        
#         def has_delete_permission(self, request, obj=None):
#             return False
