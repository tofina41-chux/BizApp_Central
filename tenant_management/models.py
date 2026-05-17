from django.conf import settings
from django.db import models
from django.contrib.auth import get_user_model

# Terminology: Tenant = Vendor (App Seller)

class Vendor(models.Model):
    """App seller profile (formerly Tenant)."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vendor_profile',
    )
    business_name = models.CharField(max_length=200)
    registration_number = models.CharField(max_length=100, blank=True, help_text="e.g. PVT-2024-12345")
    tax_id = models.CharField(max_length=50, blank=True, help_text="PIN/Tax ID")
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    
    # Financial details
    mpesa_paybill = models.CharField(max_length=10, blank=True, help_text="Where you receive payouts")
    
    # Status
    is_approved = models.BooleanField(default=False, help_text="Approved by Super Admin")
    is_active = models.BooleanField(default=True)
    
    # Tracking
    total_earned = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.business_name

    @property
    def pending_payout(self):
        return self.total_earned - self.total_paid
