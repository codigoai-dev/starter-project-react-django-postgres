"""npm run migrate: Django's migrate, one run at a time."""
import os
import sys

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.backend.settings")

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.db import connection  # noqa: E402

with connection.cursor() as cursor:
    # A second run waits here until the first finishes. Released when the connection closes.
    cursor.execute("select pg_advisory_lock(hashtext('migrate'))")
    call_command("migrate")
