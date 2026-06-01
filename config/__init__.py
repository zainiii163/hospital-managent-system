# Default to development settings
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

from .CELERY import app as celery_app

__all__ = ('celery_app',)
