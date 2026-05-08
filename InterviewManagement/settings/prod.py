"""Production settings.

Typically used by setting `DJANGO_SETTINGS_MODULE=InterviewManagement.settings.prod`.
"""

from __future__ import annotations

import os
from pathlib import Path


# Point base settings to a prod env file (optional; safe if missing).
BASE_DIR = Path(__file__).resolve().parents[2]
os.environ.setdefault("ENV_FILE", str(BASE_DIR / ".env.prod"))

from .base import *  # noqa: F403


DEBUG = False
SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"
