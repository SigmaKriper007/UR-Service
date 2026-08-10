"""
Test settings for LegalService.

Optimized for running tests with:
- Fast password hashing
- In-memory database option
- Disabled caching
- Minimal logging
"""

from .base import *  # noqa: F401, F403
import os

# SECURITY: Debug can be True for tests
DEBUG = True

# Use a simple secret key for tests
SECRET_KEY = 'test-secret-key-not-for-production'

ALLOWED_HOSTS = ['*']

# Database - SQLite in memory for fast tests
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Use MD5 password hasher for faster tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Email - Always use console backend
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# Caching - Disable for tests
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}

# Channels - Use in-memory layer
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}

# REST Framework - Relaxed permissions for tests
REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'] = [
    'rest_framework.permissions.AllowAny',
]

# Logging - Minimal output
LOGGING = {
    'version': 1,
    'disable_existing_loggers': True,
    'handlers': {
        'null': {
            'class': 'logging.NullHandler',
        },
    },
    'root': {
        'handlers': ['null'],
        'level': 'CRITICAL',
    },
}

# Disable throttling for tests
REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES'] = []

# CORS - Allow all for tests
CORS_ALLOWED_ORIGINS = ['http://testserver']
