from django.urls import path

from . import views

app_name = 'tenant_portal'

urlpatterns = [
    path('', views.tenant_signup, name='index'),
    path('signup/', views.tenant_signup, name='signup'),
    path('signup-success/', views.signup_success, name='signup_success'),
]
