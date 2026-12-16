"""API URL routing for core app."""
from django.urls import path

from core import views

urlpatterns = [
    path("health/", views.HealthCheckView.as_view(), name="health"),
    path("auth/csrf/", views.CsrfTokenView.as_view(), name="auth-csrf"),
    path("auth/register/", views.RegisterView.as_view(), name="auth-register"),
    path("auth/login/", views.LoginView.as_view(), name="auth-login"),
    path("auth/logout/", views.LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", views.MeView.as_view(), name="auth-me"),
    path("mana/today/", views.TodayManaView.as_view(), name="mana-today"),
    path("mana/recent/", views.RecentManaView.as_view(), name="mana-recent"),
    path("sessions/", views.SessionListView.as_view(), name="session-list"),
    path("sessions/today/", views.TodaySessionView.as_view(), name="session-today"),
    path(
        "sessions/<uuid:session_id>/",
        views.SessionDetailView.as_view(),
        name="session-detail",
    ),
    path(
        "sessions/<uuid:session_id>/messages/",
        views.SessionMessageCreateView.as_view(),
        name="session-messages",
    ),
    path(
        "sessions/<uuid:session_id>/sync/",
        views.SessionSyncView.as_view(),
        name="session-sync",
    ),
    path(
        "sessions/<uuid:session_id>/finish/",
        views.SessionFinishView.as_view(),
        name="session-finish",
    ),
    path("game/verses/", views.GameVersesView.as_view(), name="game-verses"),
    path("game/progress/", views.GameProgressView.as_view(), name="game-progress"),
    path(
        "internal/scrape-mana/",
        views.ScrapeManaInternalView.as_view(),
        name="internal-scrape-mana",
    ),
]
