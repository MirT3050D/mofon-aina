"""DRF serializers with strict input validation for Mofon'Aina."""
from __future__ import annotations

from datetime import date

from django.contrib.auth import password_validation
from rest_framework import serializers

from core.models import (
    ChatMessage,
    DailyMana,
    MeditationSession,
    User,
    UserPreference,
    VerseGameProgress,
)


def mask_email(email: str) -> str:
    """Mask email address so full PII is not surfaced unnecessarily in UI labels."""
    if not email or "@" not in email:
        return ""
    local, domain = email.split("@", 1)
    if len(local) <= 2:
        masked_local = "*" * len(local)
    else:
        masked_local = f"{local[0]}{'*' * (len(local) - 2)}{local[-1]}"
    return f"{masked_local}@{domain}"


class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = [
            "pastor_persona",
            "custom_pastor_style",
            "preferred_language",
            "reminder_time",
            "reminder_level",
            "streak_count",
            "grace_days_available",
            "last_completed_date",
            "onboarding_completed",
        ]
        read_only_fields = [
            "streak_count",
            "grace_days_available",
            "last_completed_date",
        ]


class UserProfileSerializer(serializers.ModelSerializer):
    age_tier = serializers.CharField(read_only=True)
    masked_email = serializers.SerializerMethodField()
    preferences = UserPreferenceSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "masked_email",
            "birth_date",
            "age_tier",
            "preferences",
        ]
        read_only_fields = ["id", "username", "age_tier", "masked_email"]

    def get_masked_email(self, obj: User) -> str:
        return mask_email(obj.email)


class RegisterSerializer(serializers.Serializer):
    username = serializers.RegexField(
        regex=r"^[a-zA-Z0-9._-]{3,32}$",
        error_messages={
            "invalid": "Username must be 3-32 characters using letters, numbers, '.', '_', or '-'."
        },
    )
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    first_name = serializers.CharField(
        max_length=60, required=False, allow_blank=True, default=""
    )
    password = serializers.CharField(
        write_only=True, min_length=12, max_length=128, trim_whitespace=False
    )
    birth_date = serializers.DateField(required=False, allow_null=True)
    pastor_persona = serializers.ChoiceField(
        choices=UserPreference.Persona.choices, default=UserPreference.Persona.BRO
    )
    custom_pastor_style = serializers.CharField(
        max_length=280, required=False, allow_blank=True, default=""
    )
    preferred_language = serializers.ChoiceField(
        choices=UserPreference.Language.choices, default=UserPreference.Language.MG
    )
    reminder_time = serializers.TimeField(required=False)
    reminder_level = serializers.ChoiceField(
        choices=UserPreference.ReminderLevel.choices,
        default=UserPreference.ReminderLevel.GENTLE,
    )

    def validate_username(self, value: str) -> str:
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def validate_birth_date(self, value: date | None) -> date | None:
        if value is None:
            return None
        today = date.today()
        if value > today or value.year < 1900:
            raise serializers.ValidationError("Please provide a valid birth date.")
        return value

    def validate(self, attrs):
        candidate = User(
            username=attrs["username"],
            email=attrs.get("email", ""),
            first_name=attrs.get("first_name", ""),
        )
        password_validation.validate_password(attrs["password"], user=candidate)
        return attrs

    def create(self, validated_data):
        pref_fields = {
            "pastor_persona": validated_data.pop("pastor_persona"),
            "custom_pastor_style": " ".join(
                validated_data.pop("custom_pastor_style", "").split()
            )[:280],
            "preferred_language": validated_data.pop("preferred_language"),
            "reminder_level": validated_data.pop("reminder_level"),
            "onboarding_completed": bool(validated_data.get("birth_date")),
        }
        if "reminder_time" in validated_data:
            pref_fields["reminder_time"] = validated_data.pop("reminder_time")

        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            first_name=validated_data.get("first_name", ""),
            password=validated_data["password"],
            birth_date=validated_data.get("birth_date"),
        )
        UserPreference.objects.create(user=user, **pref_fields)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(
        write_only=True, max_length=128, trim_whitespace=False
    )


class ProfileUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=60, required=False, allow_blank=True)
    birth_date = serializers.DateField(required=False, allow_null=True)
    pastor_persona = serializers.ChoiceField(
        choices=UserPreference.Persona.choices, required=False
    )
    custom_pastor_style = serializers.CharField(
        max_length=280, required=False, allow_blank=True
    )
    preferred_language = serializers.ChoiceField(
        choices=UserPreference.Language.choices, required=False
    )
    reminder_time = serializers.TimeField(required=False)
    reminder_level = serializers.ChoiceField(
        choices=UserPreference.ReminderLevel.choices, required=False
    )
    onboarding_completed = serializers.BooleanField(required=False)

    def validate_birth_date(self, value: date | None) -> date | None:
        if value is None:
            return None
        if value > date.today() or value.year < 1900:
            raise serializers.ValidationError("Please provide a valid birth date.")
        return value


class DailyManaSerializer(serializers.ModelSerializer):
    display_explanation = serializers.SerializerMethodField()
    is_adapted = serializers.SerializerMethodField()
    adapted_for_tier = serializers.SerializerMethodField()

    class Meta:
        model = DailyMana
        fields = [
            "id",
            "date",
            "reference",
            "verse_text",
            "mana_explanation",
            "display_explanation",
            "is_adapted",
            "adapted_for_tier",
            "source_url",
            "created_at",
        ]
        read_only_fields = fields

    def _resolve_adaptation(self, obj: DailyMana) -> tuple[str, bool, str]:
        user = self.context.get("user")
        if not user or not getattr(user, "is_authenticated", False):
            return obj.mana_explanation, False, "ADULT"
        age_tier = getattr(user, "age_tier", "ADULT")
        if age_tier not in ("KID", "TEEN"):
            return obj.mana_explanation, False, "ADULT"
        prefs = getattr(user, "preferences", None)
        language = prefs.preferred_language if prefs else UserPreference.Language.MG
        generate = bool(self.context.get("generate_adaptation", False))
        from core.services.pastor_ai import get_adapted_mana_explanation

        text, adapted = get_adapted_mana_explanation(
            obj,
            age_tier=age_tier,
            language=language,
            generate_if_missing=generate,
        )
        return text, adapted, age_tier

    def get_display_explanation(self, obj: DailyMana) -> str:
        text, _, _ = self._resolve_adaptation(obj)
        return text

    def get_is_adapted(self, obj: DailyMana) -> bool:
        _, adapted, _ = self._resolve_adaptation(obj)
        return adapted

    def get_adapted_for_tier(self, obj: DailyMana) -> str:
        _, _, tier = self._resolve_adaptation(obj)
        return tier


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ["id", "session", "role", "content", "created_at"]
        read_only_fields = ["id", "session", "role", "created_at"]


class ChatMessageInputSerializer(serializers.Serializer):
    content = serializers.CharField(min_length=1, max_length=2000)


class OfflineMessageItemSerializer(serializers.Serializer):
    content = serializers.CharField(min_length=1, max_length=2000)
    client_created_at = serializers.DateTimeField(required=False)


class SessionSyncInputSerializer(serializers.Serializer):
    messages = OfflineMessageItemSerializer(many=True, max_length=20)
    finish_session = serializers.BooleanField(default=False)


class MeditationSessionSerializer(serializers.ModelSerializer):
    mana = DailyManaSerializer(read_only=True)
    messages = ChatMessageSerializer(many=True, read_only=True)

    class Meta:
        model = MeditationSession
        fields = [
            "id",
            "mana",
            "status",
            "summary_card",
            "started_at",
            "completed_at",
            "messages",
        ]
        read_only_fields = fields


class MeditationSessionListSerializer(serializers.ModelSerializer):
    mana = DailyManaSerializer(read_only=True)
    message_count = serializers.IntegerField(source="messages.count", read_only=True)

    class Meta:
        model = MeditationSession
        fields = [
            "id",
            "mana",
            "status",
            "summary_card",
            "started_at",
            "completed_at",
            "message_count",
        ]
        read_only_fields = fields


class VerseGameProgressSerializer(serializers.ModelSerializer):
    reference = serializers.CharField(source="mana.reference", read_only=True)

    class Meta:
        model = VerseGameProgress
        fields = ["id", "mana", "reference", "level", "score", "completed_at"]
        read_only_fields = ["id", "reference", "completed_at"]

    def validate_level(self, value: int) -> int:
        if value not in (1, 2, 3):
            raise serializers.ValidationError("Level must be 1, 2, or 3.")
        return value

    def validate_score(self, value: int) -> int:
        if value > 1000:
            raise serializers.ValidationError("Score exceeds allowed maximum.")
        return value
