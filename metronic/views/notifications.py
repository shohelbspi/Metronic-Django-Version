from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..models import Notification
from ..permissions import superadmin_required


@superadmin_required
def index(request):
    qs = Notification.objects.filter(
        content_type__app_label='metronic',
        content_type__model='user',
        object_id=request.user.pk,
    )
    page = Paginator(qs, 10).get_page(request.GET.get('page'))
    return render(request, 'metronic/notification.html', {'notifications': page, 'page_title': 'Notifications'})


@superadmin_required
@require_POST
def mark_read_all(request):
    Notification.objects.filter(
        content_type__app_label='metronic',
        content_type__model='user',
        object_id=request.user.pk,
    ).mark_all_read()
    messages.success(request, 'All notifications marked as read.')
    return redirect('metronic:notifications_index')


@superadmin_required
@require_POST
def clear_all(request):
    Notification.objects.filter(
        content_type__app_label='metronic',
        content_type__model='user',
        object_id=request.user.pk,
    ).delete()
    messages.success(request, 'All notifications cleared.')
    return redirect('metronic:notifications_index')


@superadmin_required
@require_POST
def mark_as_read(request, pk):
    notification = get_object_or_404(
        Notification,
        pk=pk,
        content_type__app_label='metronic',
        content_type__model='user',
        object_id=request.user.pk,
    )
    notification.mark_as_read()
    messages.success(request, 'Notification marked as read.')
    return redirect('metronic:notifications_index')
