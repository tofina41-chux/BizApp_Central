from django.urls import path
from . import views

app_name = 'super_admin'

urlpatterns = [
    path('login/', views.SuperAdminLoginView.as_view(), name='login'),
    path('logout/', views.super_admin_logout, name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('vendors/', views.vendor_list, name='vendor_list'),
    path('vendors/<int:pk>/', views.vendor_detail, name='vendor_detail'),
    path('apps/pending/', views.pending_apps, name='pending_apps'),
    path('apps/<int:pk>/approve/', views.approve_app, name='approve_app'),
    path('settings/', views.platform_settings, name='platform_settings'),
]
