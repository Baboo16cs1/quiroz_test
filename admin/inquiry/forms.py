from django import forms
from .models import Inquiry
from django.core.validators import RegexValidator

class InquiryForm(forms.ModelForm):
    phone = forms.CharField(
        validators=[RegexValidator(regex=r'^\d{10,18}$', message="Phone number must be 10-18 digits.")],
        required=True
    )

    class Meta:
        model = Inquiry
        fields = ['name', 'email', 'phone', 'venue', 'message']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError("Email is required.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone:
            raise forms.ValidationError("Phone number is required.")
        return phone

