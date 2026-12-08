"""Django settings. Values that differ between machines come from .env."""
import json
import os
import secrets
from urllib.parse import parse_qsl, unquote, urlsplit

from app.backend import env  # noqa: F401  (loads .env first)
from app.backend.manifests import ROOT, django_apps

SITE = json.loads((ROOT / "core/site.json").read_text())
SITE_URL = os.environ.get("SITE_URL", SITE["url"]).rstrip("/")

DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
APP_DEV = os.environ.get("APP_DEV") == "1"
# A new random key on each start is fine until there are logins or signed data. Then set SECRET_KEY in .env.
SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_urlsafe(50)
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]", urlsplit(SITE_URL).hostname,
                 *filter(None, os.environ.get("ALLOWED_HOSTS", "").split(","))]

INSTALLED_APPS = django_apps()
ROOT_URLCONF = "app.backend.urls"
APPEND_SLASH = False
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",  # refuses unknown host names
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "app.backend.web.guard",
    "whitenoise.middleware.WhiteNoiseMiddleware",
]
# Built files (or, in dev, files in public/), served from the site's root.
_files = ROOT / ("public" if APP_DEV else "dist/client")
WHITENOISE_ROOT = _files if _files.is_dir() else None

_db = urlsplit(os.environ.get("DATABASE_URL", "postgres://postgres:postgres@localhost:5432/app"))
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": unquote(_db.path.lstrip("/")),
    "USER": unquote(_db.username or ""),
    "PASSWORD": unquote(_db.password or ""),
    "HOST": _db.hostname or "",
    "PORT": _db.port or "",
    "OPTIONS": {"connect_timeout": 5, **dict(parse_qsl(_db.query))},
    "CONN_MAX_AGE": 60,
    "CONN_HEALTH_CHECKS": True,  # replace connections lost in a database restart
}}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True

# Errors go to the console; visitors only see fixed messages.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False}},
}
