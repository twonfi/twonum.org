#  Copyright (C) 2025-2026 twonum.org, otherwise known as Cadence A.
#  <https://www.twonum.org/>
#
#  This file is part of the twonum.org software.
#
#  twonum.org is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License as
#  published by the Free Software Foundation, either version 3 of the
#  License, or (at your option) any later version.
#
#  twonum.org is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Affero General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public
#  License along with twonum.org.  If not, see
#  <https://www.gnu.org/licenses/>.

from pathlib import Path
import os

from django.conf.global_settings import SESSION_COOKIE_SECURE
from django.contrib.messages import constants as messages
from django.utils.csp import CSP
from environ import Env

BASE_DIR = Path(__file__).resolve().parent.parent
env = Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, []),
    STATIC_ROOT=(str, ""),
    MEDIA_ROOT=(str, ""),
    SITE_ID=(int, 1),
    INSTALLED_APPS=(list, []),
    NOINDEX=(bool, True),
    SERVER=(str, ""),
    LISTENBRAINZ_USER_TOKEN=(str, None),
    MEMCACHED_LOCATION=(str, None),
    # Email
    EMAIL_SMTP_HOST=(str, ""),
    EMAIL_SMTP_PORT=(int, 25),
    EMAIL_SMTP_HOST_USER=(str, ""),
    EMAIL_SMTP_HOST_PASSWORD=(str, ""),
    EMAIL_SMTP_USE_TLS=(bool, False),
    EMAIL_SMTP_USE_SSL=(bool, False),
    EMAIL_SMTP_SSL_CERTFILE=(str, None),
    EMAIL_SMTP_SSL_KEYFILE=(str, None),
    EMAIL_SMTP_TIMEOUT=(int, 3),
)
Env.read_env(os.path.join(BASE_DIR, ".env"))


def _env_file(key: str) -> str:
    env_ = env(key)

    if env_[:2] == "./":
        return str(BASE_DIR / env_[2:])
    return str(Path(env_))


DEBUG = env("DEBUG")
SECRET_KEY = env("SECRET_KEY")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")
# No excuse to not use HTTPS
CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS]


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "django.contrib.humanize",
    "django.contrib.sitemaps",
    # Single-line stuff
    "whitenoise.runserver_nostatic",
    "tz_detect",
    "django_filters",
    "martor",
    "graphene_django",
    # DRF
    "rest_framework",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    # allauth
    # "allauth_ui",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.mfa",
    "widget_tweaks",
    # Auto-delete files after change in the associated object
    "django_cleanup.apps.CleanupConfig",
    # django-comments-xtd (in this order!)
    # "django_comments_xtd",
    # "django_comments",
    # twonum.org
    "core.apps.CoreConfig",
    "doublefloat.apps.DoublefloatConfig",
    "projects.apps.ProjectsConfig",
    "about.apps.AboutConfig",
    "home.apps.HomeConfig",
    "pronums.apps.PronumsConfig",
    "music.apps.MusicConfig",
    "tndebug.apps.TnDebugConfig",
    "cityfolk.apps.CityFolkConfig",
    "nackle.apps.NaclstackConfig",
]
INSTALLED_APPS += env("INSTALLED_APPS")

MIDDLEWARE = [
    # Get the bots out first. The responses are pretty trivial.
    "twonumorg.middleware.BlockUserAgentsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    # WhiteNoise always goes first
    "whitenoise.middleware.WhiteNoiseMiddleware",
    # Other Django built-in middleware
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.contrib.sites.middleware.CurrentSiteMiddleware",
    # From packages
    "tz_detect.middleware.TimezoneMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
]

ROOT_URLCONF = "twonumorg.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                # Django
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.csp",
                # Cadence
                "core.context_processors.global_pokemon_question",
            ],
        },
    },
]

WSGI_APPLICATION = "twonumorg.wsgi.application"

# Email
if DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases
DATABASES = {"default": env.db()}


# Email
DEFAULT_FROM_EMAIL = env("EMAIL_FROM")
SERVER_EMAIL = env("EMAIL_FROM_SERVER")
match env("EMAIL_BACKEND"):
    case "smtp":
        EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
        EMAIL_HOST = env("EMAIL_SMTP_HOST")
        EMAIL_PORT = env("EMAIL_SMTP_PORT")
        EMAIL_HOST_USER = env("EMAIL_SMTP_HOST_USER")
        EMAIL_HOST_PASSWORD = env("EMAIL_SMTP_HOST_PASSWORD")
        EMAIL_USE_TLS = env("EMAIL_SMTP_USE_TLS")
        EMAIL_USE_SSL = env("EMAIL_SMTP_USE_SSL")
        EMAIL_SSL_CERTFILE = env("EMAIL_SMTP_SSL_CERTFILE")
        EMAIL_SSL_KEYFILE = env("EMAIL_SMTP_SSL_KEYFILE")
        EMAIL_TIMEOUT = env("EMAIL_SMTP_TIMEOUT")
    case "console":
        EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
    case "dummy":
        EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
]


# Security
CORS_ALLOWED_ORIGINS = ["https://twonum.org"]
SECURE_CSP = {
    "default-src": [CSP.SELF] + CORS_ALLOWED_ORIGINS,
    "script-src": [CSP.SELF, CSP.NONCE] + CORS_ALLOWED_ORIGINS,
    "style-src": [CSP.SELF, CSP.NONCE] + CORS_ALLOWED_ORIGINS,
    "frame-ancestors": [CSP.SELF],
    "frame-src": [CSP.SELF] + CORS_ALLOWED_ORIGINS,
    "form-action": [CSP.SELF],
    "connect-src": [CSP.SELF],
    "media-src": ["*"],
    "img-src": ["*"],
    "font-src": [CSP.SELF] + CORS_ALLOWED_ORIGINS,
}
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

# HSTS
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True  # *.www.twonum.org
SECURE_HSTS_PRELOAD = True  # permanently include in browsers


# HTTPS stuff
if not DEBUG:
    CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE = True
    # SECURE_SSL_REDIRECT = True  # Issues with the Nest server?


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = "en-ca"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images) and media files
# https://docs.djangoproject.com/en/5.2/howto/static-files/

if DEBUG:
    STATIC_URL = "static/"
    STATIC_ROOT = BASE_DIR / "staticroot"

    MEDIA_URL = "/media/"
    MEDIA_ROOT = BASE_DIR / "media"
else:
    STATIC_URL = env("STATIC_URL")
    STATIC_ROOT = _env_file("STATIC_ROOT")

    MEDIA_URL = env("MEDIA_URL")
    MEDIA_ROOT = _env_file("MEDIA_ROOT")

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

# WHITENOISE_MANIFEST_STRICT = False

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Sites framework
SITE_ID = env("SITE_ID")

# Server ID (used for core.views.ping)
SERVER = env("SERVER")

# NOINDEX
# does this even work?
NOINDEX = env("NOINDEX")

# Log
LOGGING = {
    'version': 1,
    'disables_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'DEBUG',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
        '': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        }
    },
}

# Caching
#
# Cadence likes Memcached and has strong opinions on Redis.
# She calls it "corporate agplv3 abuse, basically like mongodb".
#
# You don't actually need Memcached to get the software working, but
# it's used to cache external API responses.
# If MEMCACHED_LOCATION is None, it will use whatever Django comes with,
# but it's not even a proper in-memory cache.
MEMCACHED_LOCATION = env('MEMCACHED_LOCATION')
if MEMCACHED_LOCATION:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.memcached.PyMemcacheCache',
            'LOCATION': MEMCACHED_LOCATION,
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'unique-snowflake',
        }
    }

# allauth
ACCOUNT_ADAPTER = "core.adapters.NoSignupAccountAdapter"
ACCOUNT_DEFAULT_HTTP_PROTOCOL = "https"
ACCOUNT_EMAIL_VERIFICATION = "optional" if DEBUG else "mandatory"
ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = False if DEBUG else True
ACCOUNT_SIGNUP_FIELDS = ["username*", "email*", "password1*", "password2*"]
LOGIN_REDIRECT_URL = "/"
MFA_SUPPORTED_TYPES = ["totp", "webauthn", "recovery_codes"]
MFA_PASSKEY_LOGIN_ENABLED = True if not DEBUG else False
MFA_PASSKEY_SIGNUP_ENABLED = True if not DEBUG else False

if DEBUG:
    MFA_WEBAUTHN_ALLOW_INSECURE_ORIGIN = True

# Use Argon2 to hash passwords
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
    "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
    "django.contrib.auth.hashers.ScryptPasswordHasher",
]

# DRF
REST_FRAMEWORK = {
    # Versioning
    "DEFAULT_VERSIONING_CLASS": "rest_framework.versioning.URLPathVersioning",
    "ALLOWED_VERSIONS": ["v1"],
    "DEFAULT_VERSION": "v1",
    "VERSION_PARAM": "version",
    # Filtering
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
    ],
    # Schema
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Authentication and permissions
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "nackle.authentication.NaclstackKeyAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
}

# drf-spectacular
SPECTACULAR_SETTINGS = {
    "TITLE": "twonum.org API",
    "VERSION": "1.0.0",
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "",
    "REDOC_DIST": "SIDECAR",
}

# django-graphene
GRAPHENE = {"SCHEMA": "twonumorg.schema.schema"}

# Cadence
LISTENBRAINZ_USER_TOKEN = env('LISTENBRAINZ_USER_TOKEN')
