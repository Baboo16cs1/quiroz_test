from django.urls import path, include, re_path
from userauth import views
from django.contrib import admin

app_name = 'userauth'

urlpatterns = [

    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView, name='logout'),
    path('forgot-password/', views.forgot_password_page, name='forgot_password_page'),
    path('forgot-password-submit/', views.forgot_password, name='forgot_password'),
    path('reset-password/<str:token>/', views.reset_password, name='reset_password'),
    
    # REST FRAMEWORK URLS
    re_path(r'^api/auth/', include('djoser.urls')),
    re_path(r'^api/auth/', include('djoser.urls.jwt')),

]