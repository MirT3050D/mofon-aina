"""Streak and Grace Day calculation logic for Mofon'Aina."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from core.models import UserPreference

MAX_GRACE_DAYS = 2
GRACE_DAY_EARN_INTERVAL = 7


@dataclass(frozen=True)
class StreakResult:
    streak_count: int
    grace_days_available: int
    used_grace_day: bool
    earned_grace_day: bool


def record_daily_completion(
    preferences: UserPreference,
    completed_on: date | None = None,
) -> StreakResult:
    """Update streak_count, grace_days_available, and last_completed_date idempotently."""
    today = completed_on or date.today()
    last_date = preferences.last_completed_date
    used_grace_day = False
    earned_grace_day = False

    if last_date == today:
        return StreakResult(
            streak_count=preferences.streak_count,
            grace_days_available=preferences.grace_days_available,
            used_grace_day=False,
            earned_grace_day=False,
        )

    if last_date is None:
        preferences.streak_count = 1
    else:
        delta = (today - last_date).days
        if delta < 0:
            # Backdated completion does not overwrite a newer streak date
            return StreakResult(
                streak_count=preferences.streak_count,
                grace_days_available=preferences.grace_days_available,
                used_grace_day=False,
                earned_grace_day=False,
            )
        if delta == 1:
            preferences.streak_count += 1
        elif delta == 2 and preferences.grace_days_available >= 1:
            preferences.grace_days_available -= 1
            preferences.streak_count += 1
            used_grace_day = True
        else:
            preferences.streak_count = 1
            preferences.grace_days_available = max(preferences.grace_days_available, 1)

    if (
        preferences.streak_count > 0
        and preferences.streak_count % GRACE_DAY_EARN_INTERVAL == 0
        and preferences.grace_days_available < MAX_GRACE_DAYS
    ):
        preferences.grace_days_available += 1
        earned_grace_day = True

    preferences.last_completed_date = today
    preferences.save(
        update_fields=["streak_count", "grace_days_available", "last_completed_date"]
    )
    return StreakResult(
        streak_count=preferences.streak_count,
        grace_days_available=preferences.grace_days_available,
        used_grace_day=used_grace_day,
        earned_grace_day=earned_grace_day,
    )
