from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import TenantSignupForm
from .models import TenantSignupRequest


def tenant_signup(request):
    if request.method == 'POST':
        form = TenantSignupForm(request.POST)
        if form.is_valid():
            currency, currency_symbol = form.get_currency_fields()
            signup = TenantSignupRequest.objects.create(
                marketplace_name=form.cleaned_data['marketplace_name'],
                subdomain=form.cleaned_data['subdomain'],
                country=form.cleaned_data['country'],
                currency=currency,
                currency_symbol=currency_symbol,
                admin_name=form.cleaned_data['admin_name'],
                admin_email=form.cleaned_data['admin_email'],
                admin_phone=form.cleaned_data['admin_phone'],
                business_registration=form.cleaned_data.get('business_registration', ''),
                preferred_commission=form.cleaned_data['preferred_commission'],
                payment_methods=form.cleaned_data.get('payment_methods') or [],
            )
            TenantSignupRequest.notify_super_admin(signup)
            messages.success(
                request,
                'Your marketplace application has been submitted. '
                'You will receive an email once it is reviewed.',
            )
            return redirect('tenant_portal:signup_success')
    else:
        form = TenantSignupForm()

    return render(request, 'tenant_portal/signup.html', {'form': form})


def signup_success(request):
    return render(request, 'tenant_portal/signup_success.html')
