from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

# Customize Django Admin Text
admin.site.site_header = "BizApp Super Admin"
admin.site.site_title = "BizApp Super Admin Portal"
admin.site.index_title = "Welcome to BizApp Super Admin Portal"

urlpatterns = [
    # Marketplace (Home)
    path('', include('apps.urls')),

    # Vendor Portal
    path('vendor/', include('tenant_management.vendor_urls')),

    # Super Admin (platform owner)
    path('super-admin/', include('super_admin.urls')),

    # Legacy Django admin (model editing fallback)
    path('django-admin/', admin.site.urls),

    # /admin/ → super admin dashboard
    path('admin/', RedirectView.as_view(url='/super-admin/', permanent=False)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
