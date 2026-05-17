from django.contrib import messages
from django.contrib.auth import logout, login, get_user_model
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required

from apps.models import App, Category
from .models import Vendor
from .forms import VendorRegistrationForm, AppSubmissionForm

User = get_user_model()


class VendorLoginView(LoginView):
    template_name = "vendor/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("vendor:dashboard")


def vendor_logout(request):
    logout(request)
    return redirect("marketplace:home")


def vendor_signup(request):
    """
    Handles new vendor registration. Creates a Django user account
    AND a Vendor profile in one step.
    If already logged in, links the vendor profile to the existing user.
    """
    if request.user.is_authenticated and hasattr(request.user, "vendor_profile"):
        return redirect("vendor:dashboard")

    if request.method == "POST":
        form = VendorRegistrationForm(request.POST)
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()

        if not email:
            messages.error(request, "Email is required to create your account.")
            return render(request, "vendor/signup.html", {"form": form})

        if request.user.is_authenticated and not password:
            password = None
        elif not password:
            messages.error(request, "Password is required to create your account.")
            return render(request, "vendor/signup.html", {"form": form})

        if form.is_valid():
            # Use existing user if authenticated, otherwise create new one
            if request.user.is_authenticated:
                user = request.user
                if user.email != email:
                    user.email = email
                    user.save(update_fields=["email"])
            else:
                if User.objects.filter(email=email).exists():
                    messages.error(
                        request,
                        "An account with this email already exists. Please log in.",
                    )
                    return render(request, "vendor/signup.html", {"form": form})

                username = email.split("@")[0]
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1

                user = User.objects.create_user(
                    username=username, email=email, password=password
                )

            # Create vendor profile linked to user
            vendor = form.save(commit=False)
            vendor.user = user
            vendor.save()

            # Log the new vendor in
            login(request, user)
            messages.success(
                request,
                "Application submitted! Our team will review and approve your account shortly.",
            )
            return redirect("vendor:dashboard")
    else:
        form = VendorRegistrationForm()
    return render(request, "vendor/signup.html", {"form": form})


@login_required
def dashboard(request):
    vendor = getattr(request.user, "vendor_profile", None)
    if not vendor:
        return redirect("vendor:signup")

    from apps.models import Purchase
    from django.db.models import Sum

    apps = vendor.apps.all()
    purchases = (
        Purchase.objects.filter(app__vendor=vendor)
        .select_related("customer__user", "app")
        .order_by("-created_at")
    )
    revenue_agg = purchases.aggregate(total=Sum("vendor_earned"))

    return render(
        request,
        "vendor/dashboard.html",
        {
            "vendor": vendor,
            "apps": apps,
            "pending_apps": apps.filter(is_approved=False).count(),
            "total_earned": revenue_agg["total"] or 0,
            "recent_purchases": purchases[:5],
            "total_purchases": purchases.count(),
            "total_paid_out": vendor.total_paid,
            "pending_payout": vendor.pending_payout,
        },
    )


@login_required
def app_submit(request):
    vendor = getattr(request.user, "vendor_profile", None)
    if not vendor:
        return redirect("vendor:signup")
    if not vendor.is_approved:
        messages.error(
            request, "Your vendor account must be approved before submitting apps."
        )
        return redirect("vendor:dashboard")

    if request.method == "POST":
        form = AppSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.vendor = vendor
            app.save()
            messages.success(
                request,
                "App submitted for review. We'll notify you once it's approved!",
            )
            return redirect("vendor:dashboard")
    else:
        form = AppSubmissionForm()

    from super_admin.models import Platform

    platform = Platform.get_solo()

    return render(
        request,
        "vendor/app_submit.html",
        {"form": form, "commission": platform.global_commission_default},
    )


@login_required
def app_list(request):
    vendor = getattr(request.user, "vendor_profile", None)
    if not vendor:
        return redirect("vendor:signup")
    apps = vendor.apps.all()
    return render(request, "vendor/app_list.html", {"apps": apps, "vendor": vendor})


@login_required
def customers(request):
    vendor = getattr(request.user, "vendor_profile", None)
    if not vendor:
        return redirect("vendor:signup")
    from apps.models import Purchase

    purchases = (
        Purchase.objects.filter(app__vendor=vendor)
        .select_related("customer__user", "app")
        .order_by("-created_at")
    )
    return render(
        request, "vendor/customers.html", {"purchases": purchases, "vendor": vendor}
    )
