from django import forms
from django.contrib.auth.forms import UserCreationForm
from userauth.models import User, Profile, DriverDocument

class UserRegisterForm(UserCreationForm):
    # username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    email = forms.EmailField(widget=forms.TextInput(attrs={'placeholder': 'Email Address'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Retype Password'}))        
    class Meta:
        model = User
        fields = [ 'email', 'password1', 'password2']
        
    def clean_email(self):
        email = self.cleaned_data.get("email")
        return email
    
    def clean_password1(self):
        password = self.cleaned_data.get("password1")
        return password
    
    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match.")
        return password2
    

class DriverProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'profile_picture', 'date_of_birth', 'address', 'city', 
            'state', 'country', 'zipcode', 'emergency_contact',
            'driver_license_number', 'license_expiry_date',
            'vehicle_registration_number', 'insurance_provider',
            'insurance_policy_number', 'insurance_expiry_date'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'license_expiry_date': forms.DateInput(attrs={'type': 'date'}),
            'insurance_expiry_date': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }
