from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent.parent
env = environ.Env()
environ.Env.read_env(BASE_DIR / '.env', overwrite=False)

SECRET_KEY = env('SECRET_KEY', default='insecure-core-key')
DEBUG = env.bool('DEBUG', default=False)

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'src.infrastructure.persistence',
    'src.interfaces',
]

DATABASES = {
    'default': env.db('DATABASE_URL', default='sqlite:///core.sqlite3')
}

RABBITMQ_URL = env('RABBITMQ_URL', default='amqp://guest:guest@localhost:5672/')

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': 'INFO'},
}
