from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import translation
from django.views.decorators.http import require_POST

from ..forms import ChangePasswordForm, LoginForm, ProfileForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('metronic:authorization_welcome')

    form = LoginForm(request.POST or None, request=request)
    if request.method == 'POST' and form.is_valid():
        auth_login(request, form.user)
        if not form.cleaned_data.get('remember'):
            request.session.set_expiry(0)
        next_url = request.GET.get('next') or request.POST.get('next')
        return redirect(next_url or 'metronic:authorization_welcome')

    return render(request, 'metronic/auth/login.html', {'form': form, 'page_title': 'Terminal Login'})


@require_POST
def logout_view(request):
    auth_logout(request)
    return redirect('metronic:login')


@login_required
def profile_view(request):
    return render(request, 'metronic/auth/profile.html', {'user_obj': request.user, 'page_title': 'Profile'})


@login_required
def profile_edit_view(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            avatar = form.cleaned_data.get('avatar')
            if avatar:
                user.delete_file(user.avatar_image)
                user.save_file(avatar, 'avatar')
            messages.success(request, 'Profile Updated')
            return redirect('metronic:profile')
    else:
        form = ProfileForm(instance=user)

    return render(request, 'metronic/auth/profile_edit.html', {
        'form': form, 'user_obj': user, 'page_title': 'Profile Edit',
    })


@login_required
def show_change_password_form(request):
    return render(request, 'metronic/auth/change_password.html', {
        'user_obj': request.user, 'page_title': 'Change Password',
    })


@login_required
@require_POST
def update_password(request):
    form = ChangePasswordForm(request.POST, user=request.user)
    if form.is_valid():
        request.user.set_password(form.cleaned_data['password'])
        request.user.save(update_fields=['password'])
        messages.success(request, 'Password Updated')
    else:
        for error in form.errors.get('__all__', []):
            messages.error(request, error)
        for field, errors in form.errors.items():
            if field == '__all__':
                continue
            for error in errors:
                messages.error(request, error)
    return redirect('metronic:show_change_password_form')


def change_locale(request, locale='en'):
    request.session['locale'] = locale
    if request.user.is_authenticated:
        request.user.locale = locale
        request.user.save(update_fields=['locale'])
    translation.activate(locale)
    referer = request.META.get('HTTP_REFERER')
    return redirect(referer or 'metronic:authorization_welcome')
