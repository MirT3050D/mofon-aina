"""Custom authentication for Cloud Scheduler internal endpoints (no @csrf_exempt)."""
from __future__ import annotations

import hmac
from dataclasses import dataclass

from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


@dataclass(frozen=True)
class SchedulerPrincipal:
    pk: str = "cloud-scheduler"
    username: str = "cloud-scheduler"
    is_authenticated: bool = True
    is_active: bool = True
    is_staff: bool = False


class SchedulerSecretAuthentication(BaseAuthentication):
    """Authenticates internal Cloud Scheduler requests via X-Scheduler-Secret header."""

    header_name = "HTTP_X_SCHEDULER_SECRET"

    def authenticate(self, request):
        expected = getattr(settings, "SCHEDULER_SECRET", "")
        provided = request.META.get(self.header_name, "")
        if not expected or not provided:
            raise AuthenticationFailed("Invalid scheduler credentials.")
        if not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
            raise AuthenticationFailed("Invalid scheduler credentials.")
        return (SchedulerPrincipal(), None)
