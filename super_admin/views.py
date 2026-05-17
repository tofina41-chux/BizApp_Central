from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from .decorators import super_admin_required
from .models import Platform
from tenant_management.models import Vendor
from apps.models import App


class SuperAdminLoginView(LoginView):
    template_name = "super_admin/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("super_admin:dashboard")


def super_admin_logout(request):
    logout(request)
    return redirect("super_admin:login")


@super_admin_required
def dashboard(request):
    from apps.models import Purchase
    from django.db.models import Sum

    platform = Platform.get_solo()
    revenue_agg = Purchase.objects.aggregate(
        total_platform=Sum("platform_earned"),
        total_vendor_paid=Sum("vendor_earned"),
        total_sales=Sum("price_paid"),
    )
    context = {
        "platform": platform,
        "total_vendors": Vendor.objects.count(),
        "pending_vendors": Vendor.objects.filter(is_approved=False).count(),
        "total_apps": App.objects.count(),
        "pending_apps": App.objects.filter(is_approved=False).count(),
        "platform_revenue": revenue_agg["total_platform"] or 0,
        "total_vendor_paid": revenue_agg["total_vendor_paid"] or 0,
        "total_sales": revenue_agg["total_sales"] or 0,
        "total_purchases": Purchase.objects.count(),
        "recent_purchases": Purchase.objects.select_related(
            "app", "customer__user"
        ).order_by("-created_at")[:5],
    }
    return render(request, "super_admin/dashboard.html", context)


@super_admin_required
def vendor_list(request):
    vendors = Vendor.objects.all()
    return render(request, "super_admin/vendor_list.html", {"vendors": vendors})


@super_admin_required
def vendor_detail(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "approve":
            vendor.is_approved = True
            vendor.save()
            messages.success(request, f'Vendor "{vendor.business_name}" approved.')
        return redirect("super_admin:vendor_detail", pk=pk)
    return render(request, "super_admin/vendor_detail.html", {"vendor": vendor})


@super_admin_required
def pending_apps(request):
    apps = App.objects.filter(is_approved=False)
    return render(request, "super_admin/pending_apps.html", {"apps": apps})


@super_admin_required
def approve_app(request, pk):
    if request.method != "POST":
        return redirect("super_admin:pending_apps")
    app = get_object_or_404(App, pk=pk)
    app.is_approved = True
    app.is_active = True
    app.save()
    messages.success(request, f'App "{app.name}" approved and live.')
    return redirect("super_admin:pending_apps")


@super_admin_required
def platform_settings(request):
    platform = Platform.get_solo()
    if request.method == "POST":
        platform.global_commission_default = request.POST.get(
            "commission", platform.global_commission_default
        )
        platform.save()
        messages.success(request, "Settings updated.")
    return render(request, "super_admin/settings.html", {"platform": platform})
