from django.contrib import admin
from .models import Category, App, Customer, Purchase

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(App)
class AppAdmin(admin.ModelAdmin):
    list_display = ('name', 'vendor', 'app_type', 'customer_price', 'is_approved', 'is_active')
    list_filter = ('app_type', 'is_approved', 'is_active', 'is_featured')
    search_fields = ('name', 'vendor__business_name')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'business_name', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone_number')

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('customer', 'app', 'purchase_type', 'status', 'price_paid', 'created_at')
    list_filter = ('purchase_type', 'status', 'created_at')