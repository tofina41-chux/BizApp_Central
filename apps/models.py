import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone
from tenant_management.models import Vendor


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, blank=True, default="fa-app-store")

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class App(models.Model):
    """App uploaded by vendor"""

    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name="apps")
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="apps"
    )

    # Basic info
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)

    APP_TYPES = [
        ("web", "Web Application (SaaS)"),
        ("exe", "Desktop Application (.exe)"),
        ("mobile", "Mobile App"),
    ]
    app_type = models.CharField(max_length=10, choices=APP_TYPES)

    # Descriptions
    short_description = models.CharField(max_length=300)
    full_description = models.TextField()
    features = models.JSONField(default=list, blank=True)

    # Delivery URLs
    web_app_url = models.URLField(blank=True, help_text="For web apps")
    download_url = models.URLField(blank=True, help_text="For .exe or APK")
    demo_url = models.URLField(blank=True)

    # Pricing (Vendor sets their price)
    vendor_price = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="What vendor wants to earn"
    )

    # Platform commission (set globally by Super Admin, applied automatically)
    platform_commission_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=20
    )

    # Trial settings
    has_free_trial = models.BooleanField(default=True)
    trial_days = models.IntegerField(default=14)

    # Media
    logo = models.FileField(upload_to="app_logos/", blank=True)
    screenshots = models.JSONField(default=list, blank=True)

    # Status
    is_active = models.BooleanField(default=False)  # False = pending approval
    is_approved = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)

    # Metrics
    total_sales = models.IntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    @property
    def customer_price(self):
        """Price customer pays = vendor's listed price"""
        return self.vendor_price.quantize(Decimal("1"))

    @property
    def platform_commission_amount(self):
        """Platform's cut (deducted from vendor's earnings)"""
        return (self.vendor_price * (self.platform_commission_percent / 100)).quantize(
            Decimal("1")
        )

    @property
    def vendor_earned_amount(self):
        """What vendor receives after commission deduction"""
        return (self.vendor_price - self.platform_commission_amount).quantize(
            Decimal("1")
        )

    @property
    def app_type_icon(self):
        return {"web": "🌐", "exe": "💻", "mobile": "📱"}.get(self.app_type, "📦")

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        if is_new:
            from super_admin.models import Platform

            platform = Platform.get_solo()
            self.platform_commission_percent = platform.global_commission_default

        if not self.slug:
            from django.utils.text import slugify
            import uuid

            self.slug = f"{slugify(self.name)}-{str(uuid.uuid4())[:8]}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - KES {self.customer_price}"


class Customer(models.Model):
    """App buyer"""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_profile",
    )
    phone_number = models.CharField(max_length=15)
    business_name = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.email


class Purchase(models.Model):
    """Customer purchases app (subscription or one-time)"""

    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="purchases"
    )
    app = models.ForeignKey(App, on_delete=models.CASCADE, related_name="purchases")

    PURCHASE_TYPES = [
        ("subscription", "Monthly Subscription"),
        ("one_time", "One-time Purchase"),
    ]
    purchase_type = models.CharField(max_length=20, choices=PURCHASE_TYPES)

    STATUS_CHOICES = [
        ("trial", "Free Trial"),
        ("active", "Active"),
        ("cancelled", "Cancelled"),
        ("expired", "Expired"),
    ]
    status = models.CharField(max_length=20, default="active")

    # Pricing at time of purchase
    price_paid = models.DecimalField(max_digits=10, decimal_places=2)  # Customer price
    vendor_earned = models.DecimalField(max_digits=10, decimal_places=2)  # Vendor gets
    platform_earned = models.DecimalField(
        max_digits=10, decimal_places=2
    )  # Platform gets

    # Dates
    trial_start = models.DateTimeField(null=True, blank=True)
    trial_end = models.DateTimeField(null=True, blank=True)
    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)

    # Payment
    payment_method = models.CharField(max_length=20, default="mpesa")
    mpesa_receipt = models.CharField(max_length=100, blank=True)
    auto_renew = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.user.email} - {self.app.name}"
