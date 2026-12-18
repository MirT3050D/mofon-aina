"""REST API views for Mofon'Aina with strict authentication, CSRF, and ownership isolation."""
from __future__ import annotations

from datetime import date

from django.contrib.auth import authenticate, login, logout
from django.contrib.sessions.models import Session
from django.db import transaction
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.authentication import SchedulerSecretAuthentication
from core.models import (
    ChatMessage,
    DailyMana,
    MeditationSession,
    UserPreference,
    VerseGameProgress,
)
from core.serializers import (
    ChatMessageInputSerializer,
    ChatMessageSerializer,
    DailyManaSerializer,
    LoginSerializer,
    MeditationSessionListSerializer,
    MeditationSessionSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    SessionSyncInputSerializer,
    UserProfileSerializer,
    VerseGameProgressSerializer,
)
from core.services.pastor_ai import generate_pastor_reply, generate_summary_card
from core.services.scraper import fetch_and_ingest_mana
from core.services.streaks import record_daily_completion


def _invalidate_all_user_sessions(user_id: str) -> None:
    """Invalidate every active Django session belonging to the user."""
    now = timezone.now()
    for sess in Session.objects.filter(expire_date__gte=now).iterator():
        data = sess.get_decoded()
        if str(data.get("_auth_user_id")) == str(user_id):
            sess.delete()


def _get_today_mana() -> DailyMana | None:
    today = timezone.localdate()
    mana = DailyMana.objects.filter(date=today).first()
    if mana is not None:
        return mana
    return DailyMana.objects.order_by("-date").first()


class HealthCheckView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"status": "ok", "service": "mofon-aina-api"})


class CsrfTokenView(APIView):
    """Issues a fresh CSRF cookie for SPA clients."""

    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def get(self, request):
        token = get_token(request)
        return Response({"csrfToken": token})


class RegisterView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    @transaction.atomic
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        login(request, user)
        return Response(
            UserProfileSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            request,
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        if user is None or not user.is_active:
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        UserPreference.objects.get_or_create(user=user)
        login(request, user)
        return Response(UserProfileSerializer(user).data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "auth"

    def post(self, request):
        user_id = str(request.user.id)
        logout(request)
        _invalidate_all_user_sessions(user_id)
        return Response({"detail": "Signed out and all active sessions cleared."})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        UserPreference.objects.get_or_create(user=request.user)
        return Response(UserProfileSerializer(request.user).data)

    @transaction.atomic
    def patch(self, request):
        serializer = ProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        prefs, _ = UserPreference.objects.get_or_create(user=user)

        user_dirty = []
        if "first_name" in data:
            user.first_name = data["first_name"]
            user_dirty.append("first_name")
        if "birth_date" in data:
            user.birth_date = data["birth_date"]
            user_dirty.append("birth_date")
        if user_dirty:
            user.save(update_fields=user_dirty)

        pref_dirty = []
        for field in (
            "pastor_persona",
            "custom_pastor_style",
            "preferred_language",
            "reminder_time",
            "reminder_level",
            "onboarding_completed",
        ):
            if field in data:
                val = data[field]
                if field == "custom_pastor_style" and isinstance(val, str):
                    val = " ".join(val.split())[:280]
                setattr(prefs, field, val)
                pref_dirty.append(field)
        if pref_dirty:
            prefs.save(update_fields=pref_dirty)

        user.refresh_from_db()
        return Response(UserProfileSerializer(user).data)


class TodayManaView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        UserPreference.objects.get_or_create(user=request.user)
        mana = _get_today_mana()
        if mana is None:
            return Response(
                {"detail": "Today's Mana Isan'andro is not yet available."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            DailyManaSerializer(
                mana,
                context={"user": request.user, "generate_adaptation": True},
            ).data
        )


class RecentManaView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        UserPreference.objects.get_or_create(user=request.user)
        items = DailyMana.objects.order_by("-date")[:30]
        return Response(
            DailyManaSerializer(
                items,
                many=True,
                context={"user": request.user, "generate_adaptation": False},
            ).data
        )


class TodaySessionView(APIView):
    """Get or create today's meditation session and seed the AI Pastor's opening turn."""

    permission_classes = [IsAuthenticated]
    throttle_scope = "pastor_ai"

    @transaction.atomic
    def post(self, request):
        mana_id = request.data.get("mana_id") if isinstance(request.data, dict) else None
        if mana_id:
            mana = get_object_or_404(DailyMana, id=mana_id)
        else:
            mana = _get_today_mana()
            if mana is None:
                return Response(
                    {"detail": "No Daily Mana available yet."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        session, created = MeditationSession.objects.get_or_create(
            user=request.user,
            mana=mana,
        )
        if created or not session.messages.exists():
            opening = generate_pastor_reply(session=session, user_message=None)
            ChatMessage.objects.create(
                session=session,
                role=ChatMessage.Role.MODEL,
                content=opening,
            )

        session.refresh_from_db()
        return Response(
            MeditationSessionSerializer(session).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class SessionListView(APIView):
    """Lists only the authenticated user's meditation sessions (Spiritual Journal)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        sessions = (
            MeditationSession.objects.filter(user=request.user)
            .select_related("mana")
            .prefetch_related("messages")[:60]
        )
        return Response(MeditationSessionListSerializer(sessions, many=True).data)


class SessionDetailView(APIView):
    """Fetch a single session strictly owned by request.user."""

    permission_classes = [IsAuthenticated]

    def get(self, request, session_id):
        session = get_object_or_404(
            MeditationSession.objects.select_related("mana").prefetch_related("messages"),
            id=session_id,
            user=request.user,
        )
        return Response(MeditationSessionSerializer(session).data)


class SessionMessageCreateView(APIView):
    """Submit a user reflection message and receive an AI Pastor reply."""

    permission_classes = [IsAuthenticated]
    throttle_scope = "pastor_ai"

    @transaction.atomic
    def post(self, request, session_id):
        session = get_object_or_404(
            MeditationSession.objects.select_related("mana"),
            id=session_id,
            user=request.user,
        )
        serializer = ChatMessageInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_msg = ChatMessage.objects.create(
            session=session,
            role=ChatMessage.Role.USER,
            content=serializer.validated_data["content"].strip(),
        )
        pastor_text = generate_pastor_reply(session=session, user_message=user_msg.content)
        pastor_msg = ChatMessage.objects.create(
            session=session,
            role=ChatMessage.Role.MODEL,
            content=pastor_text,
        )
        return Response(
            {
                "user_message": ChatMessageSerializer(user_msg).data,
                "pastor_message": ChatMessageSerializer(pastor_msg).data,
            },
            status=status.HTTP_201_CREATED,
        )


class SessionSyncView(APIView):
    """Offline-first sync endpoint: receives queued user messages & returns Pastor reply."""

    permission_classes = [IsAuthenticated]
    throttle_scope = "pastor_ai"

    @transaction.atomic
    def post(self, request, session_id):
        session = get_object_or_404(
            MeditationSession.objects.select_related("mana"),
            id=session_id,
            user=request.user,
        )
        serializer = SessionSyncInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        queued = serializer.validated_data["messages"]
        last_user_content = None
        for item in queued:
            content = item["content"].strip()
            ChatMessage.objects.create(
                session=session,
                role=ChatMessage.Role.USER,
                content=content,
            )
            last_user_content = content

        if last_user_content:
            reply_text = generate_pastor_reply(
                session=session, user_message=last_user_content
            )
            ChatMessage.objects.create(
                session=session,
                role=ChatMessage.Role.MODEL,
                content=reply_text,
            )

        streak_info = None
        if serializer.validated_data["finish_session"]:
            card = generate_summary_card(session)
            session.summary_card = card
            session.status = MeditationSession.Status.COMPLETED
            session.completed_at = timezone.now()
            session.save(update_fields=["summary_card", "status", "completed_at"])
            prefs, _ = UserPreference.objects.get_or_create(user=request.user)
            streak = record_daily_completion(prefs, completed_on=session.mana.date)
            streak_info = {
                "streak_count": streak.streak_count,
                "grace_days_available": streak.grace_days_available,
                "used_grace_day": streak.used_grace_day,
                "earned_grace_day": streak.earned_grace_day,
            }

        session.refresh_from_db()
        return Response(
            {
                "session": MeditationSessionSerializer(session).data,
                "streak": streak_info,
            }
        )


class SessionFinishView(APIView):
    """Generates structured Summary Card, completes session, and updates user streak."""

    permission_classes = [IsAuthenticated]
    throttle_scope = "pastor_ai"

    @transaction.atomic
    def post(self, request, session_id):
        session = get_object_or_404(
            MeditationSession.objects.select_related("mana"),
            id=session_id,
            user=request.user,
        )
        card = generate_summary_card(session)
        session.summary_card = card
        session.status = MeditationSession.Status.COMPLETED
        session.completed_at = timezone.now()
        session.save(update_fields=["summary_card", "status", "completed_at"])

        prefs, _ = UserPreference.objects.get_or_create(user=request.user)
        streak = record_daily_completion(prefs, completed_on=session.mana.date)

        session.refresh_from_db()
        return Response(
            {
                "session": MeditationSessionSerializer(session).data,
                "streak": {
                    "streak_count": streak.streak_count,
                    "grace_days_available": streak.grace_days_available,
                    "used_grace_day": streak.used_grace_day,
                    "earned_grace_day": streak.earned_grace_day,
                },
            }
        )


class GameVersesView(APIView):
    """Returns verses from the user's read/completed Mana history (fallback: recent 10)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        session_mana_ids = list(
            MeditationSession.objects.filter(user=request.user).values_list(
                "mana_id", flat=True
            )
        )
        if session_mana_ids:
            verses = DailyMana.objects.filter(id__in=session_mana_ids).order_by("-date")[:30]
        else:
            verses = DailyMana.objects.order_by("-date")[:10]
        return Response(DailyManaSerializer(verses, many=True).data)


class GameProgressView(APIView):
    """Read or record verse recall game completions scoped strictly to request.user."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        entries = (
            VerseGameProgress.objects.filter(user=request.user)
            .select_related("mana")[:50]
        )
        total_score = sum(e.score for e in entries)
        return Response(
            {
                "total_score": total_score,
                "completed_rounds": len(entries),
                "history": VerseGameProgressSerializer(entries, many=True).data,
            }
        )

    def post(self, request):
        serializer = VerseGameProgressSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entry = serializer.save(user=request.user)
        return Response(
            VerseGameProgressSerializer(entry).data,
            status=status.HTTP_201_CREATED,
        )


class ScrapeManaInternalView(APIView):
    """Cloud Scheduler webhook: scrapes Mana Isan'andro with SHA-256 anti-duplicate guard."""

    authentication_classes = [SchedulerSecretAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_scope = "internal_scrape"

    def post(self, request):
        force_raw = request.query_params.get("force") or (
            request.data.get("force") if isinstance(request.data, dict) else False
        )
        force = str(force_raw).lower() in {"1", "true", "yes"}
        try:
            result = fetch_and_ingest_mana(force=force)
        except ValueError as exc:
            return Response(
                {"status": "parse_error", "detail": str(exc)},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )
        except Exception:
            return Response(
                {"status": "fetch_error", "detail": "Unable to reach Mana source."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        if not result.created:
            return Response(
                {"status": "stale_content_retrying"},
                status=status.HTTP_202_ACCEPTED,
            )

        return Response(
            {
                "status": result.status,
                "mana": DailyManaSerializer(result.mana).data,
            },
            status=status.HTTP_201_CREATED,
        )
