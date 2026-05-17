from django.contrib import admin
from .models import Platform, SuperAdmin

@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ('name', 'global_commission_default', 'support_email', 'updated_at')

@admin.register(SuperAdmin)
class SuperAdminAdmin(admin.ModelAdmin):
    list_display = ('user', 'platform', 'can_approve_vendors', 'can_approve_apps', 'created_at')
    list_filter = ('can_approve_vendors', 'can_approve_apps')
    search_fields = ('user__username', 'user__email')
