from django.contrib import admin
from .models import Vendor

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'user', 'is_approved', 'is_active', 'total_earned')
    list_filter = ('is_approved', 'is_active', 'created_at')
    search_fields = ('business_name', 'email', 'phone_number')
    readonly_fields = ('total_earned', 'total_paid')
