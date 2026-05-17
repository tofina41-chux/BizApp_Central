from django.contrib import admin

from .models import TenantSignupRequest


@admin.register(TenantSignupRequest)
class TenantSignupRequestAdmin(admin.ModelAdmin):
    list_display = (
        'marketplace_name', 'subdomain', 'country', 'status',
        'admin_email', 'created_at',
    )
    list_filter = ('status', 'country')
    search_fields = ('marketplace_name', 'subdomain', 'admin_email')
    readonly_fields = ('created_at', 'updated_at', 'reviewed_at', 'created_tenant')
