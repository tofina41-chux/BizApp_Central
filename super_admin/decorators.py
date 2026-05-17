from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import SuperAdmin


def super_admin_required(view_func):
    """Allow Django superusers, staff users, or users with a SuperAdmin profile."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)
        if SuperAdmin.objects.filter(user=request.user).exists():
            return view_func(request, *args, **kwargs)
        raise PermissionDenied("Super admin access required.")

    return login_required(wrapper)
