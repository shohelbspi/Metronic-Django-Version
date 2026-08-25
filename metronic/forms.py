from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm

from .models import Role, User


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    remember = forms.BooleanField(required=False)

    def __init__(self, *args, request=None, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get('email')
        password = cleaned.get('password')
        if email and password:
            self.user = authenticate(self.request, username=email, password=password)
            if self.user is None:
                raise forms.ValidationError('These credentials do not match our records.')
        return cleaned


class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)
    role = forms.ModelChoiceField(queryset=Role.objects.all(), empty_label='Choose...')

    class Meta:
        model = User
        fields = ['name', 'email', 'role']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['password'].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user


class RoleForm(forms.ModelForm):
    class Meta:
        model = Role
        fields = ['title']


class ProfileForm(forms.ModelForm):
    avatar = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ['name', 'email']


class StyledPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))

    def get_users(self, email):
        """Base implementation filters `is_active` -- a Python property here
        (derived from `status`, the actual Laravel-migrated column), not a
        queryable field, so it's re-implemented against `status` directly."""
        active_users = User._default_manager.filter(email__iexact=email, status=True)
        return (
            u for u in active_users
            if u.has_usable_password() and u.email.lower() == email.lower()
        )


class StyledSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(
        label='New password', widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )
    new_password2 = forms.CharField(
        label='Confirm new password', widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )


class ChangePasswordForm(forms.Form):
    current_password = forms.CharField(widget=forms.PasswordInput)
    password = forms.CharField(widget=forms.PasswordInput, min_length=6)
    password_confirmation = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_current_password(self):
        current_password = self.cleaned_data['current_password']
        if not self.user.check_password(current_password):
            raise forms.ValidationError('The current password is incorrect.')
        return current_password

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') and cleaned.get('password_confirmation'):
            if cleaned['password'] != cleaned['password_confirmation']:
                raise forms.ValidationError('Password confirmation does not match.')
        return cleaned
