from django import template
from django.utils.translation import gettext as _

from ..sidebar_menu import SIDEBAR_MENU

register = template.Library()


def _visible(entry, user, is_superadmin):
    if entry.get('superadmin_only'):
        return is_superadmin
    permission = entry.get('permission')
    if not permission:
        return True
    return is_superadmin or user.has_permission(permission)


@register.inclusion_tag('metronic/elements/sidebar_menu.html', takes_context=True)
def sidebar(context):
    request = context['request']
    user = request.user
    is_superadmin = user.is_authenticated and user.is_superadmin()
    current_path = request.path.lstrip('/')

    items = []
    for entry in SIDEBAR_MENU:
        if not user.is_authenticated:
            continue
        if 'header' in entry:
            if not _visible(entry, user, is_superadmin):
                continue
            items.append({'is_header': True, 'title': _(entry['header'])})
        else:
            if not _visible(entry, user, is_superadmin):
                continue
            url = entry['url']
            items.append({
                'is_header': False,
                'title': _(entry['title']),
                'icon': entry.get('icon', 'bullet bullet-dot'),
                'url': url,
                'active': current_path == url.lstrip('/'),
            })

    return {'items': items}
