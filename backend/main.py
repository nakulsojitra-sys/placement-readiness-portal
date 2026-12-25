"""Vercel entrypoint; local development still uses app.main:app."""

import os
import secrets

if os.getenv("VERCEL"):
    os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/placement_portal.db")
    os.environ.setdefault("STORAGE_DIR", "/tmp/placement-storage")
    os.environ.setdefault("UPLOAD_DIR", "/tmp/placement-storage/uploads")
    os.environ.setdefault("LOCAL_VECTOR_PATH", "/tmp/placement-storage/vector_store.json")
    # Set a stable JWT_SECRET_KEY in Vercel for sessions shared across instances.
    os.environ.setdefault("JWT_SECRET_KEY", secrets.token_urlsafe(48))

from app.main import app, settings

if os.getenv("VERCEL") and settings.demo_mode:
    from app.demo_seed import seed_demo_resources

    app.add_event_handler("startup", seed_demo_resources)
