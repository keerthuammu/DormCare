from .base import *

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'dormDB',
        'USER': 'root',
        'PASSWORD': '2208',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
