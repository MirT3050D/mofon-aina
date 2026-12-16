from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    ChatMessage,
    DailyMana,
    MeditationSession,
    User,
    UserPreference,
    VerseGameProgress,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Profile", {"fields": ("birth_date",)}),)
    list_display = ("username", "email", "age_tier", "is_staff")


admin.site.register(UserPreference)
admin.site.register(DailyMana)
admin.site.register(MeditationSession)
admin.site.register(ChatMessage)
admin.site.register(VerseGameProgress)
