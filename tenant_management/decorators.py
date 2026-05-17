from functools import wraps
from django.contrib.auth.decorators import login_required


def vendor_required(view_func):
    """Require the logged-in user to have a vendor profile."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        from django.shortcuts import redirect
        vendor = getattr(request.user, 'vendor_profile', None)
        if not vendor:
            return redirect('vendor:signup')
        return view_func(request, *args, **kwargs)

    return login_required(wrapper)
