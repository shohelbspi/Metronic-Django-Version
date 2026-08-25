from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import File, Notification, Role, RolePermission, Setting, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    ordering = ['email']
    list_display = ['email', 'name', 'role', 'is_staff', 'is_superuser', 'status']
    list_filter = ['is_staff', 'is_superuser', 'status', 'role']
    search_fields = ['email', 'name']
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('name', 'role', 'locale', 'status')}),
        ('Permissions', {'fields': ('is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'password1', 'password2'),
        }),
    )
    readonly_fields = ()


class RolePermissionInline(admin.TabularInline):
    model = RolePermission
    extra = 0


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['title', 'alias', 'created_at']
    inlines = [RolePermissionInline]


@admin.register(Setting)
class SettingAdmin(admin.ModelAdmin):
    list_display = ['option', 'group', 'text']
    list_filter = ['group']


admin.site.register(File)
admin.site.register(Notification)
