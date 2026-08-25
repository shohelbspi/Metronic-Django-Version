import json

from django.apps import apps
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from ..models import Setting
from ..permissions import superadmin_required


def _blocked_modules():
    row = Setting.objects.filter(option='blocked_modules').first()
    return json.loads(row.text) if row and row.text else []


@superadmin_required
def get_modules(request):
    modules = sorted(
        cfg.name for cfg in apps.get_app_configs()
        if not cfg.name.startswith('django.')
    )
    return render(request, 'metronic/modules.html', {
        'modules': modules,
        'blocked_modules': _blocked_modules(),
        'page_title': 'Settings',
    })


@superadmin_required
@require_POST
def update(request):
    modules = request.POST.getlist('modules')
    Setting.objects.update_or_create(
        option='blocked_modules',
        defaults={'text': json.dumps(modules), 'group': 'system'},
    )
    messages.success(request, 'Modules updated successfully.')
    return redirect('metronic:authorization_app_modules')
