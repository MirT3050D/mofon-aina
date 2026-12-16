"""Core domain models for Mofon'Aina."""
from __future__ import annotations

import uuid
from datetime import date, time

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    birth_date = models.DateField(null=True, blank=True)

    @property
    def age_tier(self) -> str:
        if not self.birth_date:
            return "ADULT"
        today = date.today()
        age = today.year - self.birth_date.year - (
            (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
        )
        if age < 13:
            return "KID"
        if age < 18:
            return "TEEN"
        return "ADULT"


class UserPreference(models.Model):
    class Persona(models.TextChoices):
        BRO = "BRO", "Big Brother / Friend"
        SHEPHERD = "SHEPHERD", "Warm Shepherd"
        COACH = "COACH", "Direct Study Coach"

    class Language(models.TextChoices):
        MG = "mg", "Malagasy"
        FR = "fr", "Français"
        EN = "en", "English"

    class ReminderLevel(models.IntegerChoices):
        GENTLE = 1, "Gentle Notification"
        ALARM = 2, "Persistent Alarm"
        FOCUS_LOCK = 3, "In-App Focus Lock"

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="preferences"
    )
    pastor_persona = models.CharField(
        max_length=20, choices=Persona.choices, default=Persona.BRO
    )
    custom_pastor_style = models.CharField(max_length=280, blank=True, default="")
    preferred_language = models.CharField(
        max_length=5, choices=Language.choices, default=Language.MG
    )
    reminder_time = models.TimeField(default=time(7, 0))
    reminder_level = models.IntegerField(
        choices=ReminderLevel.choices, default=ReminderLevel.GENTLE
    )
    streak_count = models.PositiveIntegerField(default=0)
    grace_days_available = models.PositiveSmallIntegerField(default=1)
    last_completed_date = models.DateField(null=True, blank=True)
    onboarding_completed = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"Preferences<{self.user_id}>"


class DailyMana(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField(unique=True, db_index=True)
    reference = models.CharField(max_length=120)
    verse_text = models.TextField()
    mana_explanation = models.TextField()
    adapted_explanations = models.JSONField(default=dict, blank=True)
    source_url = models.URLField(max_length=500)
    content_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self) -> str:
        return f"{self.date} - {self.reference}"


class MeditationSession(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    mana = models.ForeignKey(
        DailyMana, on_delete=models.CASCADE, related_name="sessions"
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.IN_PROGRESS
    )
    summary_card = models.JSONField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "mana")
        ordering = ["-mana__date", "-started_at"]

    def __str__(self) -> str:
        return f"Session<{self.user_id}:{self.mana.date}>"


class ChatMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        MODEL = "model", "AI Pastor"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        MeditationSession, on_delete=models.CASCADE, related_name="messages"
    )
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Message<{self.role}:{self.id}>"


class VerseGameProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="game_progress"
    )
    mana = models.ForeignKey(DailyMana, on_delete=models.CASCADE)
    level = models.PositiveSmallIntegerField()
    score = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-completed_at"]

    def __str__(self) -> str:
        return f"Game<{self.user_id}:L{self.level}:{self.score}>"
