"""Runs every *_test.py under core/ and features/ with Django's test runner (unittest style)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.backend.settings")
names = [".".join(f.with_suffix("").parts) for top in ("core", "features") for f in Path(top).rglob("*_test.py")]
if not names:
    sys.exit(print("No Python tests yet."))

import django  # noqa: E402
from django.test.utils import get_runner  # noqa: E402

django.setup()
from django.conf import settings  # noqa: E402

# A test database is created only if a test needs one.
sys.exit(bool(get_runner(settings)().run_tests(names)))
