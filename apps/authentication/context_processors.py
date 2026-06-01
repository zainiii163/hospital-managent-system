from .redirects import get_dashboard_url_for_user
from .role_menus import get_menu_for_role


def auth_dashboard(request):
    """Expose the current user's dashboard URL in templates."""
    if request.user.is_authenticated:
        return {'user_dashboard_url': get_dashboard_url_for_user(request.user)}
    return {'user_dashboard_url': '/login/'}


def rbac_context(request):
    """Expose role menu and RBAC context to all templates."""
    if not request.user.is_authenticated:
        return {
            'role_menu': [],
            'user_role': None,
            'unread_notifications_count': 0,
        }

    unread_count = 0
    try:
        from apps.dashboard.models import Notification
        unread_count = Notification.objects.filter(
            user=request.user,
            is_read=False,
        ).count()
    except Exception:
        pass

    return {
        'role_menu': get_menu_for_role(request.user.role),
        'user_role': request.user.role,
        'unread_notifications_count': unread_count,
    }
