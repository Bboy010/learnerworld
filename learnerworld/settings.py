"""
Configuration Django pour Learnerworld
Plateforme e-learning pour le marché africain francophone
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# SÉCURITÉ — À changer en production
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-secret-key-change-in-production-!@#$%')
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Applications
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    # Nos applications
    'accounts',
    'courses',
    'quizzes',
    'payments',
    'blog',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'learnerworld.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'courses.context_processors.site_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'learnerworld.wsgi.application'

# Base de données — SQLite pour dev, PostgreSQL pour prod
DATABASES = {
    'default': {
        'ENGINE': os.environ.get('DB_ENGINE', 'django.db.backends.sqlite3'),
        'NAME': os.environ.get('DB_NAME', BASE_DIR / 'db.sqlite3'),
        'USER': os.environ.get('DB_USER', ''),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', ''),
        'PORT': os.environ.get('DB_PORT', ''),
    }
}

# Validation des mots de passe
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Modèle utilisateur personnalisé
AUTH_USER_MODEL = 'accounts.User'

# Internationalisation
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Abidjan'
USE_I18N = True
USE_TZ = True

# Fichiers statiques et médias
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Redirections d'authentification
LOGIN_URL = '/compte/connexion/'
LOGIN_REDIRECT_URL = '/cours/'
LOGOUT_REDIRECT_URL = '/'

# Configuration email (pour production)
EMAIL_BACKEND = os.environ.get(
    'EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend'
)
EMAIL_HOST = os.environ.get('EMAIL_HOST', '')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', 587))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')

# ═══════════════════════════════════════════
# Configuration CinetPay (paiements mobile money + Visa)
# ═══════════════════════════════════════════
CINETPAY_API_KEY = os.environ.get('CINETPAY_API_KEY', '')
CINETPAY_SITE_ID = os.environ.get('CINETPAY_SITE_ID', '')
CINETPAY_SECRET_KEY = os.environ.get('CINETPAY_SECRET_KEY', '')
CINETPAY_BASE_URL = 'https://api-checkout.cinetpay.com/v2/payment'
CINETPAY_CHECK_URL = 'https://api-checkout.cinetpay.com/v2/payment/check'

# Tarification (en FCFA)
PRICING = {
    'gratuit': {
        'name': 'Gratuit',
        'price': 0,
        'max_courses': 2,
        'has_quiz': True,
        'has_certificate': False,
        'has_pdf': False,
        'has_support': False,
    },
    'essentiel': {
        'name': 'Essentiel',
        'price': 1500,
        'price_annual': 12600,  # 1500 × 12 × 0.70 = 12 600 FCFA/an (30% de réduction)
        'max_courses': None,  # Illimité
        'has_quiz': True,
        'has_certificate': False,
        'has_pdf': True,
        'has_support': False,
    },
    'premium': {
        'name': 'Premium',
        'price': 3000,
        'price_annual': 25200,  # 3000 × 12 × 0.70 = 25 200 FCFA/an (30% de réduction)
        'max_courses': None,
        'has_quiz': True,
        'has_certificate': True,
        'has_pdf': True,
        'has_support': True,
    },
}

# Réseaux sociaux
SOCIAL_LINKS = {
    'youtube': 'https://youtube.com/@learnerworld',  # À modifier
    'tiktok': 'https://tiktok.com/@learnerworld',    # À modifier
    'facebook': 'https://facebook.com/learnerworld',  # À modifier
}

# Sécurité en production
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_SSL_REDIRECT = True
