from django.contrib import messages
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from .models import App, Category, Customer, Purchase

User = get_user_model()


def home(request):
    featured_apps = App.objects.filter(
        is_featured=True, is_approved=True, is_active=True
    )
    categories = Category.objects.all()
    return render(
        request,
        "apps/home.html",
        {
            "featured_apps": featured_apps,
            "categories": categories,
        },
    )


def app_list(request):
    apps = App.objects.filter(is_approved=True, is_active=True)
    category_slug = request.GET.get("category")
    if category_slug:
        apps = apps.filter(category__slug=category_slug)
    return render(
        request,
        "apps/app_list.html",
        {
            "apps": apps,
            "categories": Category.objects.all(),
            "current_category": category_slug,
            "app_types": App.APP_TYPES,
        },
    )


def app_detail(request, slug):
    app = get_object_or_404(App, slug=slug, is_approved=True, is_active=True)
    already_purchased = False
    if request.user.is_authenticated and hasattr(request.user, "customer_profile"):
        already_purchased = Purchase.objects.filter(
            customer=request.user.customer_profile, app=app
        ).exists()
    return render(
        request,
        "apps/app_detail.html",
        {"app": app, "already_purchased": already_purchased},
    )


# ── Customer auth ──────────────────────────────────────────────


def customer_signup(request):
    if request.user.is_authenticated and hasattr(request.user, "customer_profile"):
        return redirect("marketplace:my_purchases")

    next_url = request.GET.get("next") or request.POST.get("next", "")

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()
        phone = request.POST.get("phone_number", "").strip()
        business = request.POST.get("business_name", "").strip()

        if not email or not password or not phone:
            messages.error(request, "Email, password and phone number are required.")
        elif User.objects.filter(email=email).exists():
            messages.error(
                request, "An account with this email already exists. Please sign in."
            )
        else:
            username = email.split("@")[0]
            base = username
            i = 1
            while User.objects.filter(username=username).exists():
                username = f"{base}{i}"
                i += 1
            user = User.objects.create_user(
                username=username, email=email, password=password
            )
            Customer.objects.create(
                user=user, phone_number=phone, business_name=business
            )
            login(request, user)
            return redirect(next_url or "marketplace:my_purchases")

    return render(request, "apps/customer_signup.html", {"next": next_url})


def customer_login(request):
    if request.user.is_authenticated and hasattr(request.user, "customer_profile"):
        return redirect("marketplace:my_purchases")

    next_url = request.GET.get("next") or request.POST.get("next", "")

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()
        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
        except User.DoesNotExist:
            user = None

        if user and hasattr(user, "customer_profile"):
            login(request, user)
            return redirect(next_url or "marketplace:my_purchases")
        else:
            messages.error(request, "Invalid email or password.")

    return render(request, "apps/customer_login.html", {"next": next_url})


def customer_logout(request):
    logout(request)
    return redirect("marketplace:home")


# ── Checkout ───────────────────────────────────────────────────


def checkout(request, slug):
    app = get_object_or_404(App, slug=slug, is_approved=True, is_active=True)

    # Must be logged in as a customer
    if not request.user.is_authenticated or not hasattr(
        request.user, "customer_profile"
    ):
        return redirect(
            f"{__import__('django.urls', fromlist=['reverse']).reverse('marketplace:customer_login')}?next={request.path}"
        )

    customer = request.user.customer_profile

    # Already purchased?
    if Purchase.objects.filter(customer=customer, app=app).exists():
        messages.info(request, f"You already have access to {app.name}.")
        return redirect("marketplace:app_detail", slug=slug)

    if request.method == "POST":
        purchase_type = "subscription" if app.app_type == "web" else "one_time"
        status = "trial" if app.has_free_trial else "active"
        now = timezone.now()

        commission = app.platform_commission_amount
        vendor_earned = app.vendor_earned_amount

        Purchase.objects.create(
            customer=customer,
            app=app,
            purchase_type=purchase_type,
            status=status,
            price_paid=app.vendor_price,
            vendor_earned=vendor_earned,
            platform_earned=commission,
            trial_start=now if status == "trial" else None,
            trial_end=now + timezone.timedelta(days=app.trial_days)
            if status == "trial"
            else None,
            subscription_start=now if status == "active" else None,
        )
        app.total_sales += 1
        app.save(update_fields=["total_sales"])

        # Update vendor earnings (after commission deduction)
        vendor = app.vendor
        vendor.total_earned += vendor_earned
        vendor.save(update_fields=["total_earned"])

        messages.success(request, f"You now have access to {app.name}!")
        return redirect("marketplace:my_purchases")

    return render(request, "apps/checkout.html", {"app": app})


@login_required(login_url="/login/")
def my_purchases(request):
    if not hasattr(request.user, "customer_profile"):
        return redirect("marketplace:customer_login")
    purchases = (
        Purchase.objects.filter(customer=request.user.customer_profile)
        .select_related("app", "app__vendor")
        .order_by("-created_at")
    )
    return render(request, "apps/my_purchases.html", {"purchases": purchases})
