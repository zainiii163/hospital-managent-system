"""
Local development settings using SQLite.
"""
from .base import *

# Use SQLite for local development (no PostgreSQL required)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Minimal installed apps for authentication only
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    'django_bootstrap5',
    'widget_tweaks',
    'apps.authentication',
    'apps.patients',
    'apps.doctors',
    'apps.appointments',
    'apps.billing',
    'core',
]

# Disable Redis for local development - override any cache settings from base
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# Remove debug toolbar from INSTALLED_APPS if present
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != 'debug_toolbar']
MIDDLEWARE = [mw for mw in MIDDLEWARE if 'debug_toolbar' not in mw]

# Disable Celery for local development
CELERY_TASK_ALWAYS_EAGER = True

# Email backend for local testing (console)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Use local URLs
ROOT_URLCONF = 'config.urls_local'
