import uuid

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.utils import timezone

from .managers import UserManager


class Role(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    title = models.CharField(max_length=128)
    alias = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'roles'
        ordering = ['id']

    def __str__(self):
        return self.title

    def has_permission(self, ability):
        return self.permissions.filter(permission=ability).exists()


class RolePermission(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    role = models.ForeignKey(Role, related_name='permissions', on_delete=models.CASCADE)
    title = models.CharField(max_length=191)
    permission = models.CharField(max_length=191)
    namespace = models.CharField(max_length=191)
    controller = models.CharField(max_length=191)
    method = models.CharField(max_length=32)
    action = models.CharField(max_length=191)
    uri = models.CharField(max_length=191)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'role_permissions'

    def __str__(self):
        return f'{self.role.title}: {self.permission}'


class FileableMixin(models.Model):
    """Mirrors the Laravel `Fileable` trait via a generic relation to File."""

    files = GenericRelation('metronic.File', content_type_field='content_type', object_id_field='object_id')

    class Meta:
        abstract = True

    @property
    def avatar_image(self):
        return self.files.filter(type='avatar').first()

    def delete_file(self, file_obj):
        if file_obj:
            file_obj.path.delete(save=False)
            file_obj.delete()

    def save_file(self, uploaded_file, file_type, title=None):
        return self.files.create(
            path=uploaded_file,
            original_name=uploaded_file.name,
            type=file_type,
            extension=uploaded_file.name.rsplit('.', 1)[-1] if '.' in uploaded_file.name else '',
            size=str(uploaded_file.size),
            file_title=title,
        )


class User(AbstractBaseUser, PermissionsMixin, FileableMixin):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    role = models.ForeignKey(Role, null=True, blank=True, on_delete=models.SET_NULL, related_name='users')
    locale = models.CharField(max_length=6, default='en')
    status = models.BooleanField(default=True)

    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.email

    @property
    def is_active(self):
        return self.status

    def is_superadmin(self):
        return self.is_superuser or bool(self.role and self.role.alias == 'admin')

    def has_permission(self, ability):
        if self.is_superadmin():
            return True
        return bool(self.role and self.role.has_permission(ability))

    def has_action_permission(self, namespace, controller, method, action):
        if not self.role_id:
            return False
        return self.role.permissions.filter(
            namespace=namespace,
            controller=controller,
            method=method,
            action=action,
        ).exists()


class Setting(models.Model):
    group = models.CharField(max_length=64, default='system')
    option = models.CharField(max_length=128, db_index=True, unique=True)
    text = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'settings'

    def __str__(self):
        return self.option


class File(models.Model):
    path = models.FileField(upload_to='uploads/')
    original_name = models.CharField(max_length=255, null=True, blank=True)
    file_title = models.CharField(max_length=255, null=True, blank=True)
    type = models.CharField(max_length=100, null=True, blank=True)
    extension = models.CharField(max_length=32, null=True, blank=True)
    size = models.CharField(max_length=32, default='0')
    order = models.IntegerField(default=0)
    default = models.BooleanField(default=False)

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    fileable = GenericForeignKey('content_type', 'object_id')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'files'

    def __str__(self):
        return self.original_name or self.path.name


class NotificationQuerySet(models.QuerySet):
    def unread(self):
        return self.filter(read_at__isnull=True)

    def mark_all_read(self):
        return self.unread().update(read_at=timezone.now())


class Notification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.CharField(max_length=191)

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    notifiable = GenericForeignKey('content_type', 'object_id')

    data = models.JSONField()
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = NotificationQuerySet.as_manager()

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.type} -> {self.notifiable}'

    def mark_as_read(self):
        if self.read_at is None:
            self.read_at = timezone.now()
            self.save(update_fields=['read_at'])
