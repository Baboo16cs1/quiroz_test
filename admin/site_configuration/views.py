from django.shortcuts import render
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.contrib import admin
from django.template.response import TemplateResponse
from decouple import config
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib import messages

# Custom Admin Login View
# This will override the default admin login view with the custom one
class CustomAdminLoginView(DjangoLoginView):
    template_name = "admin/login.html"
    redirect_authenticated_user = False
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['site_name'] = config('SITE_NAME', default='Admin') 
        return context
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_superuser:
                return redirect(reverse("admin:index"))

        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        """
        Called when valid form data has been Posted.
        """
        user = form.get_user()
        if not user.is_superuser:
            form.add_error(None, "You do not have permission to access the admin site.")
            return self.form_invalid(form)
        return super().form_valid(form)
    
# Custom Admin index view
# This will override the default admin index view with the custom one
def custom_admin_dashboard(request, extra_context=None):
    context = admin.site.each_context(request)  # include apps for sidebar
    context.update({
        'title': f"{config('SITE_NAME', default='Admin')} Dashboard",
        'site_name': config('SITE_NAME', default='Admin'),
        # 'available_apps': admin.site.get_app_list(request),  # required for sidebar
    })
    # if extra_context:
    #     context.update(extra_context)

    return TemplateResponse(request, "admin/index.html", context)