"""
View decorators for role-based access on dashboard pages.
"""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .redirects import get_dashboard_url_for_user


def role_required(*allowed_roles):
    """Restrict a view to specific roles; others go to their own dashboard."""
    allowed = set(allowed_roles)

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if request.user.role not in allowed:
                return redirect(get_dashboard_url_for_user(request.user))
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
