"""Development settings.

Selected by default in `manage.py`.
"""

from __future__ import annotations

import os
from pathlib import Path


# Point base settings to a dev env file (optional; safe if missing).
BASE_DIR = Path(__file__).resolve().parents[2]
os.environ.setdefault("ENV_FILE", str(BASE_DIR / ".env.dev"))

from .base import *  # noqa: F403


DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
]

CSRF_TRUSTED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
]

