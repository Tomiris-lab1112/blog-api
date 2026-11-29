from .base import *
from . import conf

DEBUG = conf.DEBUG

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"