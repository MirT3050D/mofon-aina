"""Security headers and HTTP method allow-list middleware."""
from __future__ import annotations

from django.http import HttpRequest, HttpResponse

ALLOWED_HTTP_METHODS = frozenset({"GET", "HEAD", "POST", "PATCH", "OPTIONS"})
NO_STORE_PREFIXES = ("/api/auth/", "/api/sessions/")

# Note: script-src remains strictly 'self' (no unsafe-inline or unsafe-eval).
# TODO(security): Replace style-src 'unsafe-inline' with nonces if Ionic removes runtime inline styles.
STRICT_CSP = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    "img-src 'self' data:; "
    "connect-src 'self'; "
    "frame-ancestors 'none'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)


class SecurityHeadersMiddleware:
    """Enforces strict HTTP method allow-list and security response headers."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.method not in ALLOWED_HTTP_METHODS:
            return HttpResponse("Method Not Allowed", status=405)

        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", STRICT_CSP)
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("X-Frame-Options", "DENY")
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
        )

        if any(request.path.startswith(prefix) for prefix in NO_STORE_PREFIXES):
            response["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
            response["Pragma"] = "no-cache"

        return response
