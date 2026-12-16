"""Root URL configuration for Mofon'Aina (API + All-in-One SPA serving)."""
from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path, re_path


def spa_index_view(request):
    """Serve the built Ionic/Vue SPA entrypoint for client-side routes."""
    dist_dir = Path(settings.FRONTEND_DIST_DIR).resolve()
    index_file = (dist_dir / "index.html").resolve()
    if not index_file.is_file() or not str(index_file).startswith(str(dist_dir) + "/"):
        return HttpResponse(
            "Mofon'Aina API is running. Build frontend/dist to serve the web app here.",
            content_type="text/plain; charset=utf-8",
            status=200,
        )
    return HttpResponse(
        index_file.read_text(encoding="utf-8"),
        content_type="text/html; charset=utf-8",
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.urls")),
    re_path(r"^(?!api/|admin/|static/|assets/).*$", spa_index_view, name="spa-index"),
]
