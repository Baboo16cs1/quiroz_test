from django.contrib import admin
from userauth.models import User, Profile, DriverDocument
from django.contrib.auth.forms import UserChangeForm
from django.utils.html import format_html
from django.contrib.auth.admin import UserAdmin

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    form = UserChangeForm
    model = User
    inlines = [ProfileInline]
    list_display = ('id', 'email', 'first_name', 'last_name',)
    ordering = ('-id',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'is_staff', 'is_superuser', 'is_active')}
        ),
    )


@admin.register(DriverDocument)
class DriverDocumentAdmin(admin.ModelAdmin):
    list_display = ('driver', 'document_type', 'status', 'expiry_date', 'created_at')
    list_filter = ('document_type', 'status')
    search_fields = ('driver__username', 'document_number')
    actions = ['approve_documents', 'reject_documents']
    
    def approve_documents(self, request, queryset):
        updated = queryset.update(status='approved', verified_by=request.user, verified_at=timezone.now())
        self.message_user(request, f'{updated} documents approved.')
    
    def reject_documents(self, request, queryset):
        updated = queryset.update(status='rejected', verified_by=request.user, verified_at=timezone.now())
        self.message_user(request, f'{updated} documents rejected.')