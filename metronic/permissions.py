import json
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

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
    # example of other app permission registrition
    # from course.permissions import permission_registry as course_permission_registry

    registry = {
        'User': _user_registry(),
        'Mise': _config_registry(),
    }
    # registry.update(course_permission_registry())
    return registry


def permission_required(codename):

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
    @wraps(view_func)
    @login_required
    def wrapped(request, *args, **kwargs):
        if request.user.is_superadmin():
            return view_func(request, *args, **kwargs)
        return render(request, 'metronic/401.html', status=401)

    return wrapped
