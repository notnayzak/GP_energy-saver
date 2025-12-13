from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        """Initialize services when Django starts"""
        from core import firebase_config
        print("Core app ready - Firebase initialized")