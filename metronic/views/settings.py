from django.contrib import messages
from django.core.cache import cache
from django.core.files.storage import default_storage
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from ..models import Setting
from ..permissions import superadmin_required

IMAGE_FIELDS = ['company_logo', 'login_logo', 'favicon']


@superadmin_required
def index(request):
    settings_qs = dict(Setting.objects.filter(group='system').values_list('option', 'text'))
    return render(request, 'metronic/settings.html', {'settings': settings_qs, 'page_title': 'Application Settings'})


@superadmin_required
@require_POST
def store(request):
    text_fields = {
        key[len('text['):-1]: value
        for key, value in request.POST.items()
        if key.startswith('text[') and key.endswith(']')
    }
    for option, value in text_fields.items():
        Setting.objects.update_or_create(option=option, defaults={'text': value, 'group': 'system'})

    for field in IMAGE_FIELDS:
        uploaded = request.FILES.get(field)
        if uploaded:
            old = Setting.objects.filter(option=field).first()
            if old and old.text and default_storage.exists(old.text):
                default_storage.delete(old.text)

            path = default_storage.save(f'settings/{field}_{uploaded.name}', uploaded)
            Setting.objects.update_or_create(option=field, defaults={'text': path, 'group': 'system'})

    cache.delete('settings')
    messages.success(request, 'Settings updated successfully')
    return redirect('metronic:settings_index')
