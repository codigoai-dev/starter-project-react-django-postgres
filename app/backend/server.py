"""The web server: npm start, and npm run dev (which restarts it when code or a manifest changes)."""
import os

import django
from django.utils.autoreload import autoreload_started, run_with_reloader

from app.backend import env  # noqa: F401  (loads .env first)
from app.backend.manifests import ROOT

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.backend.settings")


def serve():
    import waitress
    from django.core.wsgi import get_wsgi_application
    from django.urls import get_resolver

    application = get_wsgi_application()
    get_resolver().url_patterns  # load the wiring now, so mistakes show at startup
    port = int(os.environ.get("PORT", "3000"))
    print(f"http://localhost:{port}", flush=True)
    waitress.serve(application, host="0.0.0.0", port=port, _quiet=True)


def watch_manifests(sender, **_):
    sender.watch_dir(ROOT, "core/manifest.json")
    sender.watch_dir(ROOT, "features/*/manifest.json")


if __name__ == "__main__":
    django.setup()
    if os.environ.get("APP_DEV") == "1":
        autoreload_started.connect(watch_manifests)
        run_with_reloader(serve)
    else:
        serve()
