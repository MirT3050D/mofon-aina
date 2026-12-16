import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import { apiRequest, ensureCsrfToken, resetCsrfCache } from '@/services/api';
import { clearAllOfflineUserData } from '@/db/dexie';
import { setAppLanguage } from '@/i18n/useI18n';
import { scheduleDisciplineReminder } from '@/services/notifications';
import type {
  AgeTier,
  PastorPersona,
  PreferredLanguage,
  ReminderLevel,
  UserProfile,
} from '@/types/models';

export function computeAgeTierFromBirthDate(birthDateStr: string | null): AgeTier {
  if (!birthDateStr) return 'ADULT';
  const dob = new Date(`${birthDateStr}T00:00:00`);
  if (Number.isNaN(dob.getTime())) return 'ADULT';
  const today = new Date();
  let age = today.getFullYear() - dob.getFullYear();
  const monthDiff = today.getMonth() - dob.getMonth();
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
    age -= 1;
  }
  if (age < 13) return 'KID';
  if (age < 18) return 'TEEN';
  return 'ADULT';
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<UserProfile | null>(null);
  const initialized = ref(false);
  const loading = ref(false);
  const theme = ref<'daylight' | 'evening'>('daylight');

  // Reminder Level 3 — In-App Focus Lock state
  const focusLockActive = ref(false);
  const readingCompletedToday = ref(false);
  const reflectionTurnCompletedToday = ref(false);

  const isAuthenticated = computed(() => user.value !== null);
  const isFocusLocked = computed(
    () =>
      focusLockActive.value &&
      !(readingCompletedToday.value && reflectionTurnCompletedToday.value)
  );

  function applyTheme(next: 'daylight' | 'evening') {
    theme.value = next;
    if (typeof document !== 'undefined') {
      document.documentElement.setAttribute('data-theme', next);
    }
  }

  function toggleTheme() {
    applyTheme(theme.value === 'daylight' ? 'evening' : 'daylight');
  }

  async function bootstrap(): Promise<void> {
    if (initialized.value) return;
    loading.value = true;
    try {
      await ensureCsrfToken();
      const profile = await apiRequest<UserProfile>('/auth/me/');
      user.value = profile;
      setAppLanguage(profile.preferences.preferred_language);
      if (profile.preferences.reminder_level === 3) {
        const today = new Date().toISOString().slice(0, 10);
        if (profile.preferences.last_completed_date !== today) {
          focusLockActive.value = true;
        }
      }
    } catch {
      user.value = null;
    } finally {
      initialized.value = true;
      loading.value = false;
    }
  }

  async function register(payload: {
    username: string;
    email?: string;
    first_name?: string;
    password: string;
    birth_date?: string | null;
    pastor_persona: PastorPersona;
    custom_pastor_style?: string;
    preferred_language: PreferredLanguage;
    reminder_time: string;
    reminder_level: ReminderLevel;
  }): Promise<UserProfile> {
    loading.value = true;
    try {
      const profile = await apiRequest<UserProfile>('/auth/register/', {
        method: 'POST',
        body: payload,
      });
      user.value = profile;
      setAppLanguage(profile.preferences.preferred_language);
      await scheduleDisciplineReminder(
        profile.preferences.reminder_time,
        profile.preferences.reminder_level
      );
      return profile;
    } finally {
      loading.value = false;
    }
  }

  async function login(username: string, password: string): Promise<UserProfile> {
    loading.value = true;
    try {
      const profile = await apiRequest<UserProfile>('/auth/login/', {
        method: 'POST',
        body: { username, password },
      });
      user.value = profile;
      setAppLanguage(profile.preferences.preferred_language);
      return profile;
    } finally {
      loading.value = false;
    }
  }

  async function updatePreferences(payload: {
    first_name?: string;
    birth_date?: string | null;
    pastor_persona?: PastorPersona;
    custom_pastor_style?: string;
    preferred_language?: PreferredLanguage;
    reminder_time?: string;
    reminder_level?: ReminderLevel;
    onboarding_completed?: boolean;
  }): Promise<UserProfile> {
    const profile = await apiRequest<UserProfile>('/auth/me/', {
      method: 'PATCH',
      body: payload,
    });
    user.value = profile;
    setAppLanguage(profile.preferences.preferred_language);
    await scheduleDisciplineReminder(
      profile.preferences.reminder_time,
      profile.preferences.reminder_level
    );
    return profile;
  }

  function applyStreakUpdate(streakCount: number, graceDays: number) {
    if (!user.value) return;
    user.value = {
      ...user.value,
      preferences: {
        ...user.value.preferences,
        streak_count: streakCount,
        grace_days_available: graceDays,
        last_completed_date: new Date().toISOString().slice(0, 10),
      },
    };
  }

  function triggerFocusLock() {
    readingCompletedToday.value = false;
    reflectionTurnCompletedToday.value = false;
    focusLockActive.value = true;
  }

  function markReadingCompleted() {
    readingCompletedToday.value = true;
  }

  function markReflectionTurnCompleted() {
    reflectionTurnCompletedToday.value = true;
  }

  async function logout(): Promise<void> {
    try {
      await apiRequest('/auth/logout/', { method: 'POST', body: {} });
    } catch {
      // Proceed with local session cleanup even if network failed
    }
    user.value = null;
    focusLockActive.value = false;
    readingCompletedToday.value = false;
    reflectionTurnCompletedToday.value = false;
    resetCsrfCache();
    await clearAllOfflineUserData();
    if (typeof window !== 'undefined') {
      window.location.href = '/onboarding';
    }
  }

  return {
    user,
    initialized,
    loading,
    theme,
    isAuthenticated,
    focusLockActive,
    readingCompletedToday,
    reflectionTurnCompletedToday,
    isFocusLocked,
    applyTheme,
    toggleTheme,
    bootstrap,
    register,
    login,
    updatePreferences,
    applyStreakUpdate,
    triggerFocusLock,
    markReadingCompleted,
    markReflectionTurnCompleted,
    logout,
  };
});
