from django.apps import AppConfig


class MetronicConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'metronic'

    def ready(self):
        from . import signals  # noqa: F401
