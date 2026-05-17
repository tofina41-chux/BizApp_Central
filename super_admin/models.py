from django.conf import settings
from django.db import models

class Platform(models.Model):
    """Global platform settings."""
    name = models.CharField(max_length=100, default='BizApp Marketplace')
    global_commission_default = models.DecimalField(
        max_digits=5, decimal_places=2, default=20,
        help_text='Global commission % added to vendor prices.',
    )
    support_email = models.EmailField(default='support@bizapp.com')
    support_phone = models.CharField(max_length=20, default='+254700000000')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

class SuperAdmin(models.Model):
    """Platform owner profile."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='super_admin_profile',
    )
    platform = models.ForeignKey(Platform, on_delete=models.CASCADE)
    can_approve_vendors = models.BooleanField(default=True)
    can_approve_apps = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Admin: {self.user.username}"
