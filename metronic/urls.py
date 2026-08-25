from django.contrib.auth import views as auth_views
from django.urls import path

from .forms import StyledPasswordResetForm, StyledSetPasswordForm
from .views import auth, modules, notifications, roles, settings, users

app_name = 'metronic'

urlpatterns = [
    # Auth
    path('login/', auth.login_view, name='login'),
    path('logout/', auth.logout_view, name='logout'),
    path('locale-change/<str:locale>/', auth.change_locale, name='locale_change'),
    path('profile/', auth.profile_view, name='profile'),
    path('profile-edit/', auth.profile_edit_view, name='profile_edit'),
    path('change-password/', auth.show_change_password_form, name='show_change_password_form'),
    path('update-password/', auth.update_password, name='update_password'),

    # Password reset (Django's built-in views, Metronic-themed templates)
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='metronic/auth/forgot_password.html',
            email_template_name='metronic/auth/password_reset_email.html',
            subject_template_name='metronic/auth/password_reset_subject.txt',
            form_class=StyledPasswordResetForm,
            success_url='/reset-password/sent/',
            extra_context={'page_title': 'Forgot Password'},
        ),
        name='password_reset',
    ),
    path(
        'reset-password/sent/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='metronic/auth/password_reset_done.html',
            extra_context={'page_title': 'Reset Link Sent'},
        ),
        name='password_reset_done',
    ),
    path(
        'reset-password/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='metronic/auth/reset_password.html',
            form_class=StyledSetPasswordForm,
            success_url='/reset-password/complete/',
            extra_context={'page_title': 'Reset Password'},
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset-password/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='metronic/auth/password_reset_complete.html',
            extra_context={'page_title': 'Password Reset'},
        ),
        name='password_reset_complete',
    ),

    # Notifications
    path('notifications/', notifications.index, name='notifications_index'),
    path('notifications/mark-read-all-notification/', notifications.mark_read_all, name='notifications_mark_all_read'),
    path('notifications/clear-all-notification/', notifications.clear_all, name='notifications_clear_all'),
    path('notifications/mark-as-read/<uuid:pk>/', notifications.mark_as_read, name='notifications_mark_as_read'),

    # Settings
    path('settings/', settings.index, name='settings_index'),
    path('settings/store/', settings.store, name='settings_store'),

    # Authorization module
    path('authorization/', users.welcome, name='authorization_welcome'),

    path('authorization/roles/', roles.index, name='authorization_roles_index'),
    path('authorization/roles/create/', roles.create, name='authorization_roles_create'),
    path('authorization/roles/store/', roles.store, name='authorization_roles_store'),
    path('authorization/roles/<int:pk>/edit/', roles.edit, name='authorization_roles_edit'),
    path('authorization/roles/<int:pk>/update/', roles.update, name='authorization_roles_update'),
    path('authorization/roles/<int:pk>/delete/', roles.destroy, name='authorization_roles_destroy'),

    path('authorization/users/', users.index, name='authorization_users_index'),
    path('authorization/users/create/', users.create, name='authorization_users_create'),
    path('authorization/users/store/', users.store, name='authorization_users_store'),
    path('authorization/users/<int:pk>/edit/', users.edit, name='authorization_users_edit'),
    path('authorization/users/<int:pk>/update/', users.update, name='authorization_users_update'),
    path('authorization/users/<int:pk>/delete/', users.destroy, name='authorization_users_destroy'),

    path('authorization/app-modules/', modules.get_modules, name='authorization_app_modules'),
    path('authorization/app-modules/update/', modules.update, name='authorization_app_modules_update'),
]
