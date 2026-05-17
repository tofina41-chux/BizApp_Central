from django.urls import path
from . import views

app_name = 'vendor'

urlpatterns = [
    path('signup/', views.vendor_signup, name='signup'),
    path('login/', views.VendorLoginView.as_view(), name='login'),
    path('logout/', views.vendor_logout, name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('apps/submit/', views.app_submit, name='app_submit'),
    path('apps/', views.app_list, name='app_list'),
    path('customers/', views.customers, name='customers'),
]
