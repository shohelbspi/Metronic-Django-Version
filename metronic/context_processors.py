from django.core.cache import cache

from .models import Notification, Setting


def site_settings(request):
    """Replaces the Laravel `settings()` global helper: a cached key/value
    dict of every Setting row, available in every template as `settings`."""

    def _load():
        return dict(Setting.objects.values_list('option', 'text'))

    data = cache.get_or_set('settings', _load, None)
    return {'settings': data}


def notifications(request):
    """Powers the header notification bell for any authenticated user."""
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return {}

    unread = Notification.objects.filter(
        content_type__app_label='metronic',
        content_type__model='user',
        object_id=user.pk,
        read_at__isnull=True,
    )
    return {
        'unread_notifications': unread[:9],
        'unread_notifications_count': unread.count(),
    }
