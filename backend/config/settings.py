"""Django settings for Mofon'Aina backend."""
from __future__ import annotations

import logging
import os
import secrets
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ImproperlyConfigured

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get("DJANGO_DEBUG", "false").lower() in {"1", "true", "yes"}


def _resolve_secret(env_var: str, required_in_prod: bool = True) -> str:
    """Resolve a secret from environment without hardcoded fallback strings."""
    value = os.environ.get(env_var, "").strip()
    if value:
        return value
    if not DEBUG and required_in_prod:
        raise ImproperlyConfigured(f"Missing required production secret: {env_var}")
    logger.warning(
        "Generating ephemeral %s for local/test session. Instance-isolated!", env_var
    )
    return secrets.token_hex(32)


SECRET_KEY = _resolve_secret("DJANGO_SECRET_KEY", required_in_prod=True)
SCHEDULER_SECRET = _resolve_secret("SCHEDULER_SECRET", required_in_prod=False)

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if h.strip()
]

APP_ORIGINS = [
    o.strip().rstrip("/")
    for o in os.environ.get("APP_ORIGIN", "").replace("|", ",").split(",")
    if o.strip()
]
for _origin in APP_ORIGINS:
    _app_host = urlparse(_origin).hostname
    if _app_host and _app_host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_app_host)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "core.apps.CoreConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "config.middleware.SecurityHeadersMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


def _build_database_config() -> dict:
    cloud_sql_conn = os.environ.get("CLOUD_SQL_CONNECTION_NAME", "").strip()
    if cloud_sql_conn:
        # Cloud Run connects to Cloud SQL PostgreSQL 16 over the managed Unix socket
        # TODO(security): Use IAM DB authentication / mTLS where applicable and dedicated
        # least-privilege application role (never postgres superuser).
        return {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "mofon_aina"),
            "USER": os.environ.get("POSTGRES_USER", "mofon_app"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
            "HOST": f"/cloudsql/{cloud_sql_conn}",
            "PORT": "",
            "CONN_MAX_AGE": 60,
        }

    db_url = os.environ.get("DATABASE_URL", "").strip()
    if not db_url:
        return {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    parsed = urlparse(db_url)
    if parsed.scheme in {"postgres", "postgresql"}:
        # TODO(security): Enforce PostgreSQL mTLS (sslmode=verify-full + client certs)
        # and least-privilege DB role in GCP Cloud SQL production deployment.
        query_host = parse_qs(parsed.query).get("host", [""])[0]
        return {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": parsed.path.lstrip("/"),
            "USER": parsed.username or "",
            "PASSWORD": parsed.password or "",
            "HOST": query_host or parsed.hostname or "127.0.0.1",
            "PORT": "" if query_host else str(parsed.port or 5432),
            "CONN_MAX_AGE": 60,
        }
    raise ImproperlyConfigured(f"Unsupported DATABASE_URL scheme: {parsed.scheme}")


DATABASES = {"default": _build_database_config()}

AUTH_USER_MODEL = "core.User"

# Memory-hard password hashing (Argon2 primary, Scrypt fallback)
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.ScryptPasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]

# Strong password validation (min 12 chars, all characters allowed, max 128 enforced in serializer)
# TODO(security): Add leaked-password detection (e.g. k-anonymity HIBP check),
# OAuth 2.0 / OIDC sign-in, and optional MFA in production release.
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Indian/Antananarivo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# All-in-one Cloud Run SPA bundle (built by root Dockerfile Stage 1)
FRONTEND_DIST_DIR = Path(
    os.environ.get("FRONTEND_DIST_DIR", str(BASE_DIR.parent / "frontend" / "dist"))
)
if FRONTEND_DIST_DIR.is_dir():
    WHITENOISE_ROOT = FRONTEND_DIST_DIR

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Hardened session & CSRF cookies (finite lifetime, HttpOnly, SameSite, Secure in prod)
# In production over HTTPS, SameSite=None + Secure + __Host- allows both same-origin web
# and Capacitor Android/iOS native WebViews (https://localhost -> https://*.run.app).
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = os.environ.get(
    "SESSION_COOKIE_SAMESITE", "None" if not DEBUG else "Lax"
)
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7  # 7 days (finite session expiration)
SESSION_SAVE_EVERY_REQUEST = False
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SAMESITE = os.environ.get(
    "CSRF_COOKIE_SAMESITE", "None" if not DEBUG else "Lax"
)
CSRF_COOKIE_HTTPONLY = False  # Required so SPA reads CSRF token cookie for X-CSRFToken header
SESSION_COOKIE_PATH = "/"
CSRF_COOKIE_PATH = "/"

if not DEBUG:
    # Harden cookie names with __Host- prefix when served over HTTPS
    SESSION_COOKIE_NAME = "__Host-mofon_sessionid"
    CSRF_COOKIE_NAME = "__Host-mofon_csrftoken"
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
else:
    SESSION_COOKIE_NAME = "mofon_sessionid"
    CSRF_COOKIE_NAME = "mofon_csrftoken"

X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True

# Strict CORS allow-list (never wildcard '*')
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
for _origin in APP_ORIGINS:
    if _origin not in CORS_ALLOWED_ORIGINS:
        CORS_ALLOWED_ORIGINS.append(_origin)
for _cap_origin in ("https://localhost", "capacitor://localhost"):
    if _cap_origin not in CORS_ALLOWED_ORIGINS:
        CORS_ALLOWED_ORIGINS.append(_cap_origin)
CORS_ALLOW_METHODS = ["GET", "POST", "PATCH", "OPTIONS"]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CSRF_TRUSTED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
for _origin in APP_ORIGINS:
    if _origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_origin)
for _cap_origin in ("https://localhost", "capacitor://localhost"):
    if _cap_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_cap_origin)

# Django REST Framework: cookie-based SessionAuthentication + global rate limits
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/minute",
        "user": "180/minute",
        "auth": "20/minute",
        "pastor_ai": "30/minute",
        "internal_scrape": "20/hour",
    },
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "EXCEPTION_HANDLER": "core.exceptions.safe_exception_handler",
}

# Mana Isan'andro Scraper & Vertex AI settings
MANA_SOURCE_URL = os.environ.get(
    "MANA_SOURCE_URL", "https://apimana.mana-isanandro.fr/api/daily-mana-html"
)
MANA_ALLOWED_HOSTS = {
    "apimana.mana-isanandro.fr",
    "www.mana-isanandro.fr",
    "mana-isanandro.fr",
}

GCP_PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "")
GCP_LOCATION = os.environ.get("GCP_LOCATION", "global")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
# "auto" tries Vertex AI first and falls back to GEMINI_API_KEY; "local" uses offline dev fallback
PASTOR_AI_MODE = os.environ.get("PASTOR_AI_MODE", "local" if DEBUG else "auto")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
}
