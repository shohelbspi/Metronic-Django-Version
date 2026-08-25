import json

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..models import Role, RolePermission
from ..permissions import permission_registry, superadmin_required


@superadmin_required
def index(request):
    roles = Role.objects.all()
    return render(request, 'metronic/role/index.html', {'roles': roles, 'page_title': 'Role List'})


@superadmin_required
def create(request):
    return render(request, 'metronic/role/create.html', {
        'routes': permission_registry(), 'page_title': 'Role Create',
    })


def _save_permissions(role, raw_permissions):
    RolePermission.objects.filter(role=role).delete()
    for raw in raw_permissions:
        entry = json.loads(raw)
        RolePermission.objects.create(
            role=role,
            title=entry['title'],
            permission=entry['permission'],
            namespace=entry['namespace'],
            controller=entry['controller'],
            method=entry['method'],
            action=entry['action'],
            uri=entry['uri'],
        )


@superadmin_required
@require_POST
def store(request):
    try:
        with transaction.atomic():
            role = Role.objects.create(title=request.POST.get('title', ''))
            role.alias = role.title.lower().replace(' ', '_')
            role.save(update_fields=['alias'])
            _save_permissions(role, request.POST.getlist('permissions'))
        messages.success(request, 'Role created successfully')
    except Exception as exc:  # pragma: no cover - mirrors the Laravel catch-all
        messages.error(request, str(exc))
    return redirect('metronic:authorization_roles_index')


@superadmin_required
def edit(request, pk):
    role = get_object_or_404(Role.objects.prefetch_related('permissions'), pk=pk)
    permissions = list(role.permissions.values_list('permission', flat=True))
    return render(request, 'metronic/role/edit.html', {
        'role': role,
        'routes': permission_registry(),
        'permissions': permissions,
        'page_title': 'Role Edit',
    })


@superadmin_required
@require_POST
def update(request, pk):
    role = get_object_or_404(Role, pk=pk)
    try:
        with transaction.atomic():
            role.title = request.POST.get('title', '')
            role.alias = role.title.lower().replace(' ', '_')
            role.save(update_fields=['title', 'alias'])
            _save_permissions(role, request.POST.getlist('permissions'))
        messages.success(request, 'Role updated successfully')
    except Exception as exc:  # pragma: no cover
        messages.error(request, str(exc))
    return redirect('metronic:authorization_roles_index')


@superadmin_required
@require_POST
def destroy(request, pk):
    role = get_object_or_404(Role, pk=pk)
    RolePermission.objects.filter(role=role).delete()
    role.delete()
    messages.success(request, 'Role deleted successfully')
    return redirect('metronic:authorization_roles_index')
