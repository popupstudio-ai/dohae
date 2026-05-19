"""
Django settings for dohae project — production environment.
"""

import os
from dotenv import load_dotenv
from .base import BASE_DIR

load_dotenv(BASE_DIR / '.env.production', override=True)

SECRET_KEY = 'L%dvd6tbehicx4Vr#K0p5m9fj$Zg=xy7kvC2cIqK$0ykMoydgz'

DEBUG = True

ALLOWED_HOSTS = [h.strip() for h in os.environ.get('ALLOWED_HOSTS', 'localhost,43.200.38.93').split(',')]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'dohae',
        'USER': 'ubuntu',
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': 'localhost',
        'PORT': '5432'
    }
}
