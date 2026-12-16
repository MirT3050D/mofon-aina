"""Comprehensive backend test suite for Mofon'Aina."""
from __future__ import annotations

from datetime import date, timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from core.models import (
    ChatMessage,
    DailyMana,
    MeditationSession,
    User,
    UserPreference,
)
from core.services.pastor_ai import build_system_instruction, generate_summary_card
from core.services.scraper import (
    compute_content_hash,
    fetch_and_ingest_mana,
    parse_mana_html,
    validate_source_url,
)
from core.services.streaks import record_daily_completion

SAMPLE_HTML = """
<html>
  <body>
    <script>alert('xss')</script>
    <article>
      <h2 class="mana-reference">Jaona 3:16</h2>
      <blockquote class="mana-verse">
        Fa toy izao no nitiavan'Andriamanitra izao tontolo izao: nomeny ny Zanani-lahy Tokana.
      </blockquote>
      <div class="mana-explanation">
        <p>Ny fitiavan'Andriamanitra dia aseho amin'ny alalan'i Jesosy Kristy.</p>
        <p>Raiso am-pinoana izany fanomezana lehibe izany androany.</p>
      </div>
    </article>
  </body>
</html>
"""


class AgeTierModelTests(TestCase):
    def test_age_tier_calculation(self):
        today = date.today()
        kid = User(username="kid", birth_date=today - timedelta(days=365 * 10))
        teen = User(username="teen", birth_date=today - timedelta(days=365 * 15))
        adult = User(username="adult", birth_date=today - timedelta(days=365 * 28))
        no_dob = User(username="nodob", birth_date=None)

        self.assertEqual(kid.age_tier, "KID")
        self.assertEqual(teen.age_tier, "TEEN")
        self.assertEqual(adult.age_tier, "ADULT")
        self.assertEqual(no_dob.age_tier, "ADULT")


class ScraperServiceTests(TestCase):
    def test_ssrf_url_allowlist(self):
        self.assertEqual(
            validate_source_url("https://www.mana-isanandro.fr/"),
            "https://www.mana-isanandro.fr/",
        )
        with self.assertRaises(ValueError):
            validate_source_url("http://www.mana-isanandro.fr/")
        with self.assertRaises(ValueError):
            validate_source_url("https://169.254.169.254/latest/meta-data/")
        with self.assertRaises(ValueError):
            validate_source_url("https://evil.example.com/mana")

    def test_parse_and_duplicate_guard(self):
        parsed = parse_mana_html(SAMPLE_HTML, "https://www.mana-isanandro.fr/")
        self.assertEqual(parsed.reference, "Jaona 3:16")
        self.assertIn("nitiavan'Andriamanitra", parsed.verse_text)
        self.assertNotIn("alert", parsed.mana_explanation)

        first = fetch_and_ingest_mana(
            source_url="https://www.mana-isanandro.fr/",
            target_date=date.today(),
            html_override=SAMPLE_HTML,
        )
        self.assertTrue(first.created)
        self.assertIsNotNone(first.mana)

        second = fetch_and_ingest_mana(
            source_url="https://www.mana-isanandro.fr/",
            target_date=date.today() + timedelta(days=1),
            html_override=SAMPLE_HTML,
        )
        self.assertFalse(second.created)
        self.assertEqual(second.status, "stale_content_retrying")


class PastorPromptTests(TestCase):
    def test_three_layer_prompt_and_memory_injection(self):
        user = User.objects.create_user(
            username="mirana",
            password="StrongPassphrase!2026",
            birth_date=date.today() - timedelta(days=365 * 16),
        )
        prefs = UserPreference.objects.create(
            user=user,
            pastor_persona=UserPreference.Persona.SHEPHERD,
            custom_pastor_style="Speak like a gentle mentor using Malagasy proverbs and short evening prayers.",
            preferred_language=UserPreference.Language.FR,
        )
        prev_mana = DailyMana.objects.create(
            date=date.today() - timedelta(days=1),
            reference="Filipiana 4:6",
            verse_text="Aza manahy na inona na inona.",
            mana_explanation="Mivavaha alohan'ny zava-drehetra.",
            source_url="https://www.mana-isanandro.fr/",
            content_hash=compute_content_hash("Filipiana 4:6", "Aza manahy na inona na inona."),
        )
        prev_session = MeditationSession.objects.create(
            user=user,
            mana=prev_mana,
            status=MeditationSession.Status.COMPLETED,
            summary_card={
                "title": "Paix avant le travail",
                "core_lesson": "Remettre ses inquiétudes à Dieu.",
                "action_step": "Prier 2 minutes avant les cours.",
                "prayer": "Seigneur, donne-moi ta paix.",
            },
        )
        today_mana = DailyMana.objects.create(
            date=date.today(),
            reference="Salamo 23:1",
            verse_text="Jehovah no Mpiandry ahy.",
            mana_explanation="Mitantana antsika Andriamanitra.",
            source_url="https://www.mana-isanandro.fr/",
            content_hash=compute_content_hash("Salamo 23:1", "Jehovah no Mpiandry ahy."),
        )

        instruction = build_system_instruction(
            user=user,
            preferences=prefs,
            mana=today_mana,
            recent_sessions=[prev_session],
        )
        self.assertIn("Christ-centered Christian pastor", instruction)
        self.assertIn("GENERATIONAL CALIBRATION (TEEN)", instruction)
        self.assertIn("PERSONA & LANGUAGE (SHEPHERD / French)", instruction)
        self.assertIn("USER CUSTOM STYLE PREFERENCE", instruction)
        self.assertIn("Malagasy proverbs", instruction)
        self.assertIn("RECENT PASTORAL MEMORY (Last 3 Reflections)", instruction)
        self.assertIn("Prier 2 minutes avant les cours.", instruction)

        session = MeditationSession.objects.create(user=user, mana=today_mana)
        card = generate_summary_card(session)
        for key in ("title", "core_lesson", "action_step", "prayer"):
            self.assertIn(key, card)
            self.assertTrue(card[key].strip())


class StreakServiceTests(TestCase):
    def test_streak_and_grace_day_progression(self):
        user = User.objects.create_user(
            username="streak_user", password="StrongPassphrase!2026"
        )
        prefs = UserPreference.objects.create(user=user)
        day1 = date(2026, 12, 1)

        r1 = record_daily_completion(prefs, completed_on=day1)
        self.assertEqual(r1.streak_count, 1)
        self.assertEqual(r1.grace_days_available, 1)

        # Idempotent same day
        r1_again = record_daily_completion(prefs, completed_on=day1)
        self.assertEqual(r1_again.streak_count, 1)

        # Consecutive day
        r2 = record_daily_completion(prefs, completed_on=day1 + timedelta(days=1))
        self.assertEqual(r2.streak_count, 2)

        # Missed 1 day -> consumes Grace Day and preserves streak
        r3 = record_daily_completion(prefs, completed_on=day1 + timedelta(days=3))
        self.assertEqual(r3.streak_count, 3)
        self.assertTrue(r3.used_grace_day)
        self.assertEqual(r3.grace_days_available, 0)

        # Advance 4 more consecutive days to reach 7 and earn a grace day
        current = day1 + timedelta(days=3)
        for step in range(1, 5):
            res = record_daily_completion(prefs, completed_on=current + timedelta(days=step))
        self.assertEqual(res.streak_count, 7)
        self.assertTrue(res.earned_grace_day)
        self.assertEqual(res.grace_days_available, 1)

        # Large gap resets streak to 1
        r_reset = record_daily_completion(prefs, completed_on=current + timedelta(days=20))
        self.assertEqual(r_reset.streak_count, 1)


@override_settings(
    SCHEDULER_SECRET="test-scheduler-secret-value-1234567890",
    PASTOR_AI_MODE="local",
)
class ApiSecurityAndFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.mana = DailyMana.objects.create(
            date=date.today(),
            reference="Salamo 23:1-3",
            verse_text="Jehovah no Mpiandry ahy, tsy hanan-java-mahory aho.",
            mana_explanation="Mitantana sy miaro antsika ny Tompo.",
            source_url="https://www.mana-isanandro.fr/",
            content_hash=compute_content_hash(
                "Salamo 23:1-3", "Jehovah no Mpiandry ahy, tsy hanan-java-mahory aho."
            ),
        )

    def test_unauthenticated_blocked_and_security_headers(self):
        resp = self.client.get("/api/mana/today/")
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(resp["X-Content-Type-Options"], "nosniff")
        self.assertEqual(resp["X-Frame-Options"], "DENY")
        self.assertIn("default-src 'self'", resp["Content-Security-Policy"])
        self.assertIn("camera=()", resp["Permissions-Policy"])

        # Disallowed HTTP method TRACE
        trace_resp = self.client.generic("TRACE", "/api/health/")
        self.assertEqual(trace_resp.status_code, 405)

    def test_registration_password_policy_and_argon2(self):
        weak = self.client.post(
            "/api/auth/register/",
            {"username": "shortpw", "password": "too-short"},
            format="json",
        )
        self.assertEqual(weak.status_code, 400)

        strong = self.client.post(
            "/api/auth/register/",
            {
                "username": "hery.mana",
                "email": "hery@example.com",
                "first_name": "Hery",
                "password": "GracefulMorning!2026",
                "birth_date": "1998-05-12",
                "pastor_persona": "BRO",
                "custom_pastor_style": "Keep reflections short and encouraging before morning commute.",
                "preferred_language": "mg",
                "reminder_level": 3,
            },
            format="json",
        )
        self.assertEqual(strong.status_code, 201)
        self.assertEqual(strong.data["age_tier"], "ADULT")
        self.assertEqual(strong.data["masked_email"], "h**y@example.com")
        self.assertEqual(
            strong.data["preferences"]["custom_pastor_style"],
            "Keep reflections short and encouraging before morning commute.",
        )

        # Updating custom_pastor_style via PATCH /api/auth/me/
        patched = self.client.patch(
            "/api/auth/me/",
            {"custom_pastor_style": "Use gentle metaphors from nature and focus on gratitude."},
            format="json",
        )
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(
            patched.data["preferences"]["custom_pastor_style"],
            "Use gentle metaphors from nature and focus on gratitude.",
        )

        user = User.objects.get(username="hery.mana")
        self.assertTrue(user.password.startswith("argon2$"))

    def test_end_to_end_meditation_sync_idor_and_logout(self):
        # User A registers
        self.client.post(
            "/api/auth/register/",
            {
                "username": "user_alpha",
                "password": "StrongAlphaPassword!2026",
                "birth_date": "2000-01-10",
            },
            format="json",
        )

        # Fetch today's mana
        mana_resp = self.client.get("/api/mana/today/")
        self.assertEqual(mana_resp.status_code, 200)
        self.assertEqual(mana_resp.data["reference"], "Salamo 23:1-3")

        # Start today's session -> gets Pastor opening message
        sess_resp = self.client.post("/api/sessions/today/", {}, format="json")
        self.assertEqual(sess_resp.status_code, 201)
        session_id = sess_resp.data["id"]
        self.assertEqual(len(sess_resp.data["messages"]), 1)
        self.assertEqual(sess_resp.data["messages"][0]["role"], "model")

        # Send a reflection turn
        msg_resp = self.client.post(
            f"/api/sessions/{session_id}/messages/",
            {"content": "Mahatsapa fiadanana aho rehefa mamaky ity Salamo ity."},
            format="json",
        )
        self.assertEqual(msg_resp.status_code, 201)
        self.assertEqual(msg_resp.data["pastor_message"]["role"], "model")

        # Offline sync queue endpoint
        sync_resp = self.client.post(
            f"/api/sessions/{session_id}/sync/",
            {
                "messages": [{"content": "Hivavaka aho alohan'ny hiasa anio."}],
                "finish_session": True,
            },
            format="json",
        )
        self.assertEqual(sync_resp.status_code, 200)
        self.assertEqual(sync_resp.data["session"]["status"], "COMPLETED")
        self.assertIsNotNone(sync_resp.data["session"]["summary_card"])
        self.assertEqual(sync_resp.data["streak"]["streak_count"], 1)

        # Record verse game progress
        game_resp = self.client.post(
            "/api/game/progress/",
            {"mana": str(self.mana.id), "level": 2, "score": 150},
            format="json",
        )
        self.assertEqual(game_resp.status_code, 201)

        # User B attempts IDOR access to User A's session
        client_b = APIClient()
        client_b.post(
            "/api/auth/register/",
            {"username": "user_beta", "password": "StrongBetaPassword!2026"},
            format="json",
        )
        idor_resp = client_b.get(f"/api/sessions/{session_id}/")
        self.assertEqual(idor_resp.status_code, 404)

        # User A logs out -> subsequent /api/auth/me/ is unauthorized
        logout_resp = self.client.post("/api/auth/logout/", {}, format="json")
        self.assertEqual(logout_resp.status_code, 200)
        self.assertIn("no-store", logout_resp["Cache-Control"])
        after_logout = self.client.get("/api/auth/me/")
        self.assertEqual(after_logout.status_code, 403)

    @patch("core.services.scraper.fetch_mana_html", return_value=SAMPLE_HTML)
    def test_internal_scheduler_scrape_endpoint(self, _mock_fetch):
        unauth = self.client.post("/api/internal/scrape-mana/", {}, format="json")
        self.assertEqual(unauth.status_code, 403)

        headers = {"HTTP_X_SCHEDULER_SECRET": "test-scheduler-secret-value-1234567890"}
        created = self.client.post("/api/internal/scrape-mana/", {}, format="json", **headers)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["mana"]["reference"], "Jaona 3:16")

        duplicate = self.client.post("/api/internal/scrape-mana/", {}, format="json", **headers)
        self.assertEqual(duplicate.status_code, 202)
        self.assertEqual(duplicate.data["status"], "stale_content_retrying")

    def test_spa_root_route_serves_html(self):
        resp = self.client.get("/today")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("text/html", resp["Content-Type"])

