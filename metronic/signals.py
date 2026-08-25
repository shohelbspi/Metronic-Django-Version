from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def assign_superadmin_role(sender, instance, created, **kwargs):
    """Whenever a Django superuser is created, auto-assign the Superadmin role."""
    if not (created and instance.is_superuser) or instance.role_id:
        return

    from .models import Role

    role, _ = Role.objects.get_or_create(alias='admin', defaults={'title': 'Admin'})
    instance.role = role
    instance.save(update_fields=['role'])
