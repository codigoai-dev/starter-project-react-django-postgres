"""Request wiring that runs before any route."""
from urllib.parse import urlsplit

from django.conf import settings
from django.http import JsonResponse

from app.backend.pages import blank, send


def origin_of(address):
    """scheme://host[:port], without a default port."""
    parts = urlsplit(address)
    default = {"http": ":80", "https": ":443"}.get(parts.scheme, "")
    return f"{parts.scheme}://{parts.netloc.lower().removesuffix(default)}"


def guard(get_response):
    def handle(request):
        # Refuse changes sent from another website. The sender must match this request's scheme, host and port,
        # or the public SITE_URL (for HTTPS proxies).
        origin = request.headers.get("origin")
        if (request.path.startswith("/api/") and request.method not in ("GET", "HEAD", "OPTIONS")
                and origin and origin_of(origin) not in (
                    origin_of(f"{request.scheme}://{request.get_host()}"), origin_of(settings.SITE_URL))):
            return JsonResponse({"error": "Forbidden"}, status=403)
        # index.html is only the template for pages.
        if request.path == "/index.html":
            return send(request, blank(404))
        return get_response(request)
    return handle
