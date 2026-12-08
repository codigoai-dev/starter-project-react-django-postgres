"""Wiring: one route per manifest page and API, plus robots, sitemap, the welcome page and error pages."""
import html
import json
import re
from importlib import import_module

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.serializers.json import DjangoJSONEncoder
from django.http import Http404, HttpResponse, HttpResponseBase, HttpResponseNotAllowed, JsonResponse
from django.urls import re_path

from app.backend.manifests import ROOT, modules
from app.backend.pages import blank, send
from app.backend.session import get_user
from app.backend.sitemap import extra
from core.backend.http import Context, PageError

METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")


def python_module(folder, kind, name):
    return import_module(".".join([*folder.relative_to(ROOT).parts, "backend", kind, name]))


def route(path, view):
    """/docs/[slug] in a manifest, with or without a trailing slash."""
    pattern = re.sub(r"\\\[(\w+)\\\]", r"(?P<\1>[^/]+)", re.escape(path.strip("/")))
    return re_path(f"^{pattern}/?$" if pattern else "^$", view)


def status_of(error):
    if isinstance(error, PageError):
        return error.status
    return 404 if isinstance(error, Http404) else 403


def plain(value):
    """Dates, decimals and so on as JSON values."""
    return json.loads(json.dumps(value, cls=DjangoJSONEncoder))


def page_view(page, load):
    def view(request, **params):
        if request.method not in ("GET", "HEAD"):
            return HttpResponseNotAllowed(["GET", "HEAD"])
        try:
            user = get_user(request)
            data = plain(load(Context(params, request.GET.dict(), user, request))) if load else None
        except (PageError, Http404, PermissionDenied) as error:
            return send(request, blank(status_of(error)))
        meta = data.pop("_meta", None) if isinstance(data, dict) else None
        state = {"status": 200, "route": page["path"], "data": data, "params": params, "user": plain(user)}
        return send(request, state, page, meta)
    return view


def api_view(handlers):
    def view(request, **params):
        method = "GET" if request.method == "HEAD" else request.method
        handler = getattr(handlers, method, None) if method in METHODS else None
        if not handler:
            return JsonResponse({"error": "Method not allowed"}, status=405)
        try:
            result = handler(request, **params)
        except (PageError, Http404, PermissionDenied) as error:
            return JsonResponse({"error": "Request failed"}, status=status_of(error))
        return result if isinstance(result, HttpResponseBase) else JsonResponse(result, safe=False)
    return view


pages, apis = [], []
for folder, manifest in modules():
    for page in manifest.get("pages", []):
        load = python_module(folder, "loaders", page["loader"]).load if page.get("loader") else None
        pages.append((page, load))
    for api in manifest.get("api", []):
        apis.append(route(api["path"], api_view(python_module(folder, "api", api["handler"]))))


def robots(request):
    private = settings.SITE["mode"] == "private"
    text = ("User-agent: *\nDisallow: /\n" if private
            else f"User-agent: *\nDisallow: /api/\nSitemap: {settings.SITE_URL}/sitemap.xml\n")
    return HttpResponse(text, content_type="text/plain; charset=utf-8")


def sitemap(request):
    listed = [p["path"] for p, _ in pages if p.get("indexable", p["area"] == "public") and "[" not in p["path"]]
    paths = [] if settings.SITE["mode"] == "private" else [*listed, *extra]
    urls = "".join(f"<url><loc>{html.escape(settings.SITE_URL + path)}</loc></url>" for path in paths)
    return HttpResponse(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
                        content_type="application/xml; charset=utf-8")


urlpatterns = [*apis, route("/robots.txt", robots), route("/sitemap.xml", sitemap)]

# The bare-project manual. Delete welcome.html when you build the home page.
if (ROOT / "welcome.html").is_file():
    urlpatterns.append(route("/", lambda request: HttpResponse((ROOT / "welcome.html").read_text())))

# Fixed URLs first, then ones with [params].
for page, load in sorted(pages, key=lambda item: "[" in item[0]["path"]):
    urlpatterns.append(route(page["path"], page_view(page, load)))


def error_handler(status):
    """Every unknown URL or unhandled error ends here. Messages are fixed; details stay in the server log."""
    def handle(request, exception=None):
        if request.path.startswith("/api/"):
            return JsonResponse({"error": "Not found" if status == 404 else "Request failed"}, status=status)
        response = send(request, blank(status if status in (401, 403, 404) else 500))
        response.status_code = status
        return response
    return handle


handler400, handler403, handler404, handler500 = (error_handler(code) for code in (400, 403, 404, 500))
