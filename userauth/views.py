from django.shortcuts import redirect, render
import json
from userauth.forms import UserRegisterForm
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib import messages
from django.views import View
from django.http import JsonResponse
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.crypto import get_random_string
from .models import PasswordResetToken , User
from decouple import config

class RegisterView(View):

    def get(self, request):
        form = UserRegisterForm()
        context = {
            'form': form
        }
        if request.user.is_authenticated and not request.user.is_staff:
            return redirect('/dashboard')
        else:
            context = {
                    'meta_dat': {
                        'title': "Register",
                        'keywords': "Register",
                        'description': "Register",
                    },
                }
            return render(request, 'userauth/register.html',context)
    
    def post(self, request):
        form = UserRegisterForm(request.POST or None)
        if form.is_valid():
            form.save()
            json_param = {'status':1, 'message':'User created successfully..'}
            # new_user = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password1')
            auth_user = authenticate(request, email=email, password=password)
            if auth_user is not None:
                login(request, auth_user)
            return JsonResponse(json_param)
        else:
            errors = form.errors
            json_param = {'status':0, 'message':'User creation failed', 'errors':errors}
            return JsonResponse(json_param)

class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard:dashboard')
        else:
            data = {}
            data = {
                    'meta_dat': {
                        'title': "Login",
                        'keywords': "Login",
                        'description': "Login",
                    },
                }
            return render(request, 'userauth/login.html',data)
        
    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')
        next_url = request.POST.get('next', '')
        try:
            user = get_user_model().objects.get(email=email)
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                json_param = {'status':1, 'message':'User authenticated successfully','redirect_url': next_url if next_url else reverse('dashboard:dashboard')}
                return JsonResponse(json_param)
            else:
                json_param = {'status':0, 'message':'Request failed, due to unknown reasons..'}
                return JsonResponse(json_param)
        except:
            json_param = {'status':0, 'message':'Unable to authenticate you with provided credentials, please try again..'}
            return JsonResponse(json_param)

def LogoutView(request):
    logout(request)
    # messages.success(request, 'Successfully logged out')
    return redirect('userauth:login')


# Forgot Password
def forgot_password_page(request):
    return render(request, 'forgot_password.html')


def forgot_password(request):
    if request.method == 'POST':
        
        data = json.loads(request.body)
        email = data.get('email')
        
        try:
            user = User.objects.get(email=email)
            token = get_random_string(length=32)
            
            PasswordResetToken.objects.create(
                user=user,
                token=token
            )
            
            reset_link = request.build_absolute_uri(
                reverse('userauth:reset_password', kwargs={'token': token})
            )

            # return dd(reset_link)
            
            send_mail(
                'Password Reset Request',
                f'Click this link to reset your password: {reset_link}',
                'mark.developer50@gmail.com',  # Update with your email
                [email],
                fail_silently=False,
            )
            
            return JsonResponse({
                'success': True,
                'message': 'Password reset link has been sent to your email.'
            })
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'No user found with this email address.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': str(e)
            })
            
def reset_password(request, token):
    try:
        reset_token = PasswordResetToken.objects.get(token=token, is_used=False)
        if request.method == 'POST':
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')
            
            if password == confirm_password:
                reset_token.user.set_password(password)
                reset_token.user.save()
                reset_token.is_used = True
                reset_token.save()
                return JsonResponse({'success': True, 'message': 'Password reset successfully'})
            else:
                return JsonResponse({'success': False, 'message': 'Passwords do not match'})
                
        return render(request, 'userauth/reset_password.html', {'token': token})
    except PasswordResetToken.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Invalid or expired reset link'})