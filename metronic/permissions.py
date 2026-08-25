"""Static replacement for Laravel's AuthorizationMiddleware, which built its
permission list by reflecting over registered routes + each controller's
`public static $permissions` array. Django has no route/controller reflection
of that kind, so the same information is declared here up front.

Only `UserController` declared a `$permissions` array in the original
package (Role/Module/Setting/Notification controllers did not, and since
Role-create/edit only ever offers checkboxes built from that reflection,
no non-superadmin role could ever be granted access to those sections).
That behaviour is preserved: User actions are permission-gated per role,
everything else under `/authorization/`, `/settings/`, and `/notifications/`
is superadmin-only.
"""

import json
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

# Mirrors UserController::$permissions
USER_PERMISSIONS = {
    'welcome': ('user_welcome', 'User Welcome'),
    'index': ('user_index', 'User Index'),
    'create': ('user_create', 'User Create'),
    'store': ('user_store', 'User Store'),
    'edit': ('user_edit', 'User Edit'),
    'update': ('user_update', 'User Update'),
    'show': ('user_show', 'User Show'),
    'destroy': ('user_destroy', 'User Destroy'),
}

# Mirrors Config/ipermissions.php, folded in by RoleController::getConfigPermission()
CONFIG_PERMISSIONS = {
    'authorization_setting_header': 'Authorization Setting Header',
}


def _user_registry():
    entries = []
    for action, (codename, title) in USER_PERMISSIONS.items():
        entry = {
            'namespace': 'metronic.views.users',
            'controller': 'UserController',
            'method': 'GET' if action not in ('store', 'update', 'destroy') else 'POST',
            'action': action,
            'permission': codename,
            'title': title,
            'uri': f'authorization/users/{action}',
        }
        entry['json'] = json.dumps(entry)
        entries.append(entry)
    return entries


def _config_registry():
    entries = []
    for codename, title in CONFIG_PERMISSIONS.items():
        entry = {
            'namespace': 'N/A',
            'controller': 'N/A',
            'method': 'N/A',
            'action': 'N/A',
            'uri': 'N/A',
            'permission': codename,
            'title': title,
        }
        entry['json'] = json.dumps(entry)
        entries.append(entry)
    return entries


def permission_registry():
    """Grouped {controller_label: [permission entries]} used to render the
    Role create/edit checkbox tree, same shape as RoleController::getRoutes().
    Other apps contribute their own group by exposing a `permission_registry()`
    in an app-level `permissions.py`, merged in here (local import avoids a
    circular import, since app-level permissions modules import
    `permission_required` from this module)."""
    from course.permissions import permission_registry as course_permission_registry

    registry = {
        'User': _user_registry(),
        'Mise': _config_registry(),
    }
    registry.update(course_permission_registry())
    return registry


def permission_required(codename):
    """Gate a view behind a specific permission codename, with a superadmin
    bypass -- equivalent to `Gate::before` + AuthorizationMiddleware."""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(request, *args, **kwargs):
            if request.user.is_superadmin() or request.user.has_permission(codename):
                return view_func(request, *args, **kwargs)
            return render(request, 'metronic/401.html', status=401)

        return wrapped

    return decorator


def superadmin_required(view_func):
    """Gate a view behind superadmin status only (no role can be granted
    these actions in the original package -- see module docstring)."""

    @wraps(view_func)
    @login_required
    def wrapped(request, *args, **kwargs):
        if request.user.is_superadmin():
            return view_func(request, *args, **kwargs)
        return render(request, 'metronic/401.html', status=401)

    return wrapped
