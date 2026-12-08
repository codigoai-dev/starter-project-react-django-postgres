"""Turns a page's state into HTML, or into JSON for in-place navigation."""
import html
import json
from urllib.parse import quote

from django.conf import settings
from django.http import HttpResponse, JsonResponse

from app.backend.manifests import ROOT

VITE = "http://localhost:5173"


def blank(status):
    return {"status": status, "route": "", "data": None, "params": {}, "user": None}


def head_for(page, status, path, meta):
    site = settings.SITE
    info = page or {}
    ok = status == 200
    title = f"Error {status}" if not ok else meta.get("title") or info.get("title") or info.get("label")
    indexable = info.get("indexable", info.get("area") == "public")
    hidden = not ok or site["mode"] == "private" or not meta.get("indexable", indexable)
    return {
        "title": f"{title} · {site['name']}" if ok and title else title or site["name"],
        "description": meta.get("description") or info.get("description") or site["description"],
        "canonical": None if hidden else settings.SITE_URL + quote(path),
    }


def template():
    if not settings.APP_DEV:
        return (ROOT / "dist/client/index.html").read_text()
    text = (ROOT / "index.html").read_text().replace('src="/', f'src="{VITE}/')
    return text.replace("<!--head-->", f'<!--head-->\n  <script type="module" src="{VITE}/@vite/client"></script>')


def send(request, state, page=None, meta=None):
    status = state["status"]
    head = head_for(page, status, request.path, meta or {})
    # In-place navigation asks for the page's data instead of HTML.
    if request.headers.get("x-page"):
        return JsonResponse({"state": state, "head": head}, status=status,
                            headers={"vary": "x-page", "x-page": "1", "cache-control": "no-store"})
    tags = [f"<title>{html.escape(head['title'])}</title>",
            f'<meta name="description" content="{html.escape(head["description"])}">',
            f'<link rel="canonical" href="{html.escape(head["canonical"])}">' if head["canonical"]
            else '<meta name="robots" content="noindex, nofollow">']
    live = not settings.APP_DEV
    prebuilt = ROOT / "dist/pages" / f"{quote(state['route'], safe='')}.html"
    body = prebuilt.read_text() if live and status == 200 and not state["user"] and prebuilt.is_file() else ""
    built_head = ROOT / "dist/head.html"
    if live and built_head.is_file():
        tags.append(built_head.read_text())
    data = json.dumps(state).replace("<", "\\u003c")
    text = (template().replace("<!--head-->", "\n  ".join(tags))
            .replace("<!--app-->", body)
            .replace("<!--state-->", f'<script type="application/json" id="state">{data}</script>'))
    return HttpResponse(text, status=status, headers={"vary": "x-page"})
