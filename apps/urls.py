from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    path('', views.home, name='home'),
    path('apps/', views.app_list, name='app_list'),
    path('app/<slug:slug>/', views.app_detail, name='app_detail'),
    # Customer auth
    path('signup/', views.customer_signup, name='customer_signup'),
    path('login/', views.customer_login, name='customer_login'),
    path('logout/', views.customer_logout, name='customer_logout'),
    # Customer portal
    path('my-purchases/', views.my_purchases, name='my_purchases'),
    path('checkout/<slug:slug>/', views.checkout, name='checkout'),
]
