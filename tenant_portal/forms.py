from django import forms
from django.core.exceptions import ValidationError

from tenant_management.models import Tenant

from .models import TenantSignupRequest


COUNTRY_CURRENCY = {
    'Kenya': ('KES', 'KES'),
    'Tanzania': ('TZS', 'TZS'),
    'Uganda': ('UGX', 'UGX'),
    'Rwanda': ('RWF', 'RWF'),
    'Nigeria': ('NGN', 'NGN'),
    'South Africa': ('ZAR', 'ZAR'),
}


class TenantSignupForm(forms.Form):
    marketplace_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'w-full rounded-lg border border-slate-300 px-3 py-2',
            'placeholder': 'BizApp Central Kenya',
        }),
    )
    subdomain = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'flex-1 rounded-l-lg border border-slate-300 px-3 py-2',
            'placeholder': 'kenya',
        }),
    )
    country = forms.ChoiceField(
        choices=[(c, c) for c in COUNTRY_CURRENCY],
        widget=forms.Select(attrs={'class': 'w-full rounded-lg border border-slate-300 px-3 py-2'}),
    )
    admin_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'w-full rounded-lg border border-slate-300 px-3 py-2'}),
    )
    admin_email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'w-full rounded-lg border border-slate-300 px-3 py-2'}),
    )
    admin_phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'w-full rounded-lg border border-slate-300 px-3 py-2',
            'placeholder': '+254XXXXXXXXX',
        }),
    )
    business_registration = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'w-full rounded-lg border border-slate-300 px-3 py-2'}),
    )
    preferred_commission = forms.DecimalField(
        min_value=0,
        max_value=100,
        initial=15,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'w-full rounded-lg border border-slate-300 px-3 py-2',
            'step': '0.5',
        }),
    )
    payment_methods = forms.MultipleChoiceField(
        required=False,
        choices=[
            ('mpesa', 'M-Pesa'),
            ('stripe', 'Credit card (Stripe)'),
            ('airtel', 'Airtel Money'),
        ],
        widget=forms.CheckboxSelectMultiple,
    )

    def clean_subdomain(self):
        subdomain = self.cleaned_data['subdomain'].strip().lower()
        if Tenant.objects.filter(subdomain=subdomain).exists():
            raise ValidationError(f'"{subdomain}" is already taken. Choose another subdomain.')
        if TenantSignupRequest.objects.filter(
            subdomain=subdomain,
            status=TenantSignupRequest.STATUS_PENDING,
        ).exists():
            raise ValidationError(
                f'A pending application for "{subdomain}" already exists. Please wait for approval.',
            )
        return subdomain

    def get_currency_fields(self):
        country = self.cleaned_data.get('country', 'Kenya')
        return COUNTRY_CURRENCY.get(country, ('KES', 'KES'))
