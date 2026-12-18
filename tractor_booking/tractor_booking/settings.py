"""
Django settings for tractor_booking project.
Tractor rental booking website - settings file.
"""

import os
from pathlib import Path


def get_sms_setting(name, default=""):
    """Read a normal environment variable, with a Windows user-setting fallback.

    ``setx`` stores values in the Windows user environment. A terminal that was
    already open when it was run does not inherit those values, so the fallback
    lets this local Windows project use the saved setting after Django reloads.
    Environment variables still take priority for hosting/production.
    """
    value = os.getenv(name)
    if value:
        return value

    if os.name == "nt":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
                value, _ = winreg.QueryValueEx(key, name)
                return value or default
        except OSError:
            pass
    return default

BASE_DIR = Path(__file__).resolve().parent.parent

# ⚠️ Change this before putting the site online (keep it secret in production)
SECRET_KEY = "django-insecure-change-this-key-before-deploying-to-real-server"

# Set to False when you put this on a real server
DEBUG = True

# Add your domain name here when you buy hosting, e.g. ["mytractor.com"]
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "bookings",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "tractor_booking.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "tractor_booking.wsgi.application"

# ---------------------------------------------------------------------------
# DATABASE
# Using SQLite (a real SQL database, file-based, zero setup needed).
# If you later want MySQL/PostgreSQL, just replace this DATABASES dict --
# all the code (models/views) stays exactly the same because Django's ORM
# generates the SQL for you.
# ---------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"  # Indian Standard Time
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "bookings" / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Where the owner is redirected to after login
LOGIN_URL = "owner_login"
LOGIN_REDIRECT_URL = "owner_dashboard"
LOGOUT_REDIRECT_URL = "home"

# ---------------------------------------------------------------------------
# SMS SETTINGS
# Fill these in with your SMS provider's details (e.g. Fast2SMS, MSG91,
# Twilio). See bookings/utils.py -> send_sms() for where these are used.
# Until you fill these in, messages are just printed to the terminal/log
# so you can test the website without spending money on SMS credits.
# ---------------------------------------------------------------------------
# Set these as environment variables on the computer/server. Never commit an API
# key into this file.
SMS_PROVIDER = get_sms_setting("SMS_PROVIDER", "console")
SMS_API_KEY = get_sms_setting("SMS_API_KEY", "")
SMS_SENDER_ID = get_sms_setting("SMS_SENDER_ID", "TRACTR")
