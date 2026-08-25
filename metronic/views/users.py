from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..forms import UserForm
from ..models import Role, User
from ..permissions import permission_required


@login_required
def welcome(request):
    """The authorization landing page: plain and non-sensitive, so (unlike
    every other view here) it only requires login, not a specific
    permission -- otherwise a role granted only e.g. `user_index` would hit
    a 401 the moment they land here after signing in."""
    return render(request, 'metronic/authorization_home.html', {'page_title': 'Authorization'})


@permission_required('user_index')
def index(request):
    users = User.objects.select_related('role').all()

    name = request.GET.get('name')
    email = request.GET.get('email')
    search = request.GET.get('search')
    if name and search:
        users = users.filter(name__icontains=search)
    if email and search:
        users = users.filter(email__icontains=search)
    if not request.user.is_superadmin():
        users = users.exclude(pk=1)

    return render(request, 'metronic/user/index.html', {'users': users, 'page_title': 'User List'})


def _roles_queryset(request):
    roles = Role.objects.all()
    if not request.user.is_superadmin():
        roles = roles.exclude(pk=1)
    return roles


@permission_required('user_create')
def create(request):
    return render(request, 'metronic/user/create.html', {
        'roles': _roles_queryset(request), 'page_title': 'User Create',
    })


@permission_required('user_store')
@require_POST
def store(request):
    form = UserForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, 'User created successfully')
        return redirect('metronic:authorization_users_index')
    for errors in form.errors.values():
        for error in errors:
            messages.error(request, error)
    return render(request, 'metronic/user/create.html', {
        'roles': _roles_queryset(request), 'page_title': 'User Create',
    })


@permission_required('user_edit')
def edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    return render(request, 'metronic/user/edit.html', {
        'user_obj': user, 'roles': _roles_queryset(request), 'page_title': 'User Edit',
    })


@permission_required('user_update')
@require_POST
def update(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserForm(request.POST, instance=user)
    if form.is_valid():
        form.save()
        messages.success(request, 'User updated successfully')
        return redirect('metronic:authorization_users_index')
    for errors in form.errors.values():
        for error in errors:
            messages.error(request, error)
    return render(request, 'metronic/user/edit.html', {
        'user_obj': user, 'roles': _roles_queryset(request), 'page_title': 'User Edit',
    })


@permission_required('user_destroy')
@require_POST
def destroy(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.delete()
    messages.success(request, 'User deleted successfully')
    return redirect('metronic:authorization_users_index')
