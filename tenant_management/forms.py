from django import forms
from .models import Vendor
from apps.models import App, Category

class VendorRegistrationForm(forms.ModelForm):
    """
    Handles business profile fields only.
    Email and password are handled separately in the view to create the user account.
    """
    class Meta:
        model = Vendor
        fields = [
            'business_name', 'registration_number', 'tax_id', 
            'phone_number', 'email', 'mpesa_paybill'
        ]
        widgets = {
            'business_name': forms.TextInput(attrs={
                'class': 'field-input',
                'placeholder': 'TechSoft Solutions Ltd'
            }),
            'registration_number': forms.TextInput(attrs={
                'class': 'field-input',
                'placeholder': 'PVT-2024-12345 (optional)'
            }),
            'tax_id': forms.TextInput(attrs={
                'class': 'field-input',
                'placeholder': 'A001234567B (optional)'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'field-input',
                'placeholder': '+254722000000'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'field-input',
                'placeholder': 'business@techsoft.com'
            }),
            'mpesa_paybill': forms.TextInput(attrs={
                'class': 'field-input',
                'placeholder': '123456 (optional)'
            }),
        }


class AppSubmissionForm(forms.ModelForm):
    class Meta:
        model = App
        fields = [
            'name', 'category', 'app_type', 'short_description', 
            'full_description', 'logo', 'web_app_url', 'download_url', 
            'demo_url', 'vendor_price', 'has_free_trial', 'trial_days'
        ]
        widgets = {
            'full_description': forms.Textarea(attrs={'rows': 5}),
            'vendor_price': forms.NumberInput(attrs={'placeholder': '1000'}),
            'trial_days': forms.NumberInput(attrs={'placeholder': '14', 'min': '1', 'max': '90'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.all()
