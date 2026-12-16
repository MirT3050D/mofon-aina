<template>
  <ion-page>
    <ion-content :fullscreen="true">
      <main class="editorial-container">
        <!-- Minimal date stamp + Streak Badge + Language, Theme & Settings -->
        <header class="today-header">
          <div>
            <span class="micro-label">Mana Isan'andro</span>
            <p class="date-stamp">{{ formattedDate }}</p>
          </div>

          <div class="header-actions">
            <LanguageSwitcher @change="handleQuickLanguageChange" />

            <span
              class="pill-sage"
              :title="format(t.common.graceAvailable, { count: graceDays })"
            >
              <Flame :size="14" :stroke-width="1.75" />
              {{ streakCount }}
              {{ streakCount === 1 ? t.common.daysSingular : t.common.daysPlural }}
              <span v-if="graceDays > 0" class="grace-dot" />
            </span>

            <button
              type="button"
              class="icon-btn"
              :aria-label="
                auth.theme === 'daylight'
                  ? t.today.switchToCandlelight
                  : t.today.switchToParchment
              "
              @click="auth.toggleTheme()"
            >
              <Moon v-if="auth.theme === 'daylight'" :size="18" :stroke-width="1.6" />
              <Sun v-else :size="18" :stroke-width="1.6" />
            </button>

            <button
              type="button"
              class="icon-btn"
              :aria-label="t.today.preferencesTitle"
              @click="openSettings"
            >
              <SlidersHorizontal :size="18" :stroke-width="1.6" />
            </button>
          </div>
        </header>

        <hr class="hairline-divider" />

        <div v-if="!manaStore.isOnline" class="status-banner">
          {{ t.common.offlineReading }}
        </div>

        <div v-if="manaStore.errorMessage" class="status-banner">
          {{ manaStore.errorMessage }}
        </div>

        <article v-if="manaStore.todayMana" class="devotional-article">
          <ScriptureHero
            :reference="manaStore.todayMana.reference"
            :verse-text="manaStore.todayMana.verse_text"
          />

          <div v-if="manaStore.todayMana.is_adapted" class="adapted-row">
            <span class="pill-sage">
              {{
                manaStore.todayMana.adapted_for_tier === 'KID'
                  ? t.today.adaptedForKid
                  : t.today.adaptedForTeen
              }}
            </span>
            <button
              type="button"
              class="text-toggle-btn"
              @click="showOriginal = !showOriginal"
            >
              {{ showOriginal ? t.today.viewAdaptedMana : t.today.viewOriginalMana }}
            </button>
          </div>

          <section class="devotional-body reading-measure">
            <p
              v-for="(paragraph, idx) in explanationParagraphs"
              :key="idx"
              class="body-paragraph"
            >
              {{ paragraph }}
            </p>
          </section>

          <footer class="today-footer">
            <button type="button" class="btn-primary full-cta" @click="goToPastor">
              {{ t.today.openConversation }}
              <ArrowRight :size="17" :stroke-width="1.75" />
            </button>
          </footer>
        </article>

        <div v-else-if="manaStore.loading" class="surface-card empty-state">
          <p class="serif-display">{{ t.today.preparingMana }}</p>
        </div>

        <div v-else class="surface-card empty-state">
          <p class="serif-display">{{ t.today.noManaYet }}</p>
          <button type="button" class="btn-ghost" @click="manaStore.loadTodayMana()">
            {{ t.today.checkAgain }}
          </button>
        </div>
      </main>

      <!-- Settings & Preferences Sheet -->
      <ion-modal :is-open="settingsOpen" @didDismiss="settingsOpen = false">
        <ion-content>
          <div class="editorial-container settings-sheet">
            <header class="sheet-header">
              <div>
                <span class="micro-label">{{ t.today.preferencesTitle }}</span>
                <h2 class="serif-display sheet-title">
                  {{ auth.user?.first_name || auth.user?.username }}
                </h2>
              </div>
              <button type="button" class="btn-ghost" @click="settingsOpen = false">
                {{ t.common.close }}
              </button>
            </header>

            <div v-if="settingsNotice" class="status-banner sage">
              {{ settingsNotice }}
            </div>

            <form class="surface-card form-stack" @submit.prevent="saveSettings">
              <label class="field-group">
                <span class="micro-label">{{ t.today.personaBaseLabel }}</span>
                <select v-model="prefForm.pastor_persona" class="form-input">
                  <option value="BRO">{{ t.personas.BRO.title }}</option>
                  <option value="SHEPHERD">{{ t.personas.SHEPHERD.title }}</option>
                  <option value="COACH">{{ t.personas.COACH.title }}</option>
                </select>
              </label>

              <label class="field-group">
                <div class="label-row">
                  <span class="micro-label">{{ t.today.customStyleFreeLabel }}</span>
                  <span class="char-counter">{{ prefForm.custom_pastor_style.length }} / 280</span>
                </div>
                <textarea
                  v-model="prefForm.custom_pastor_style"
                  rows="3"
                  maxlength="280"
                  class="form-input style-textarea"
                  :placeholder="t.today.customStylePlaceholder"
                />
              </label>

              <label class="field-group">
                <span class="micro-label">{{ t.today.preferredLanguageLabel }}</span>
                <select
                  v-model="prefForm.preferred_language"
                  class="form-input"
                  @change="setLanguage(prefForm.preferred_language)"
                >
                  <option value="mg">Malagasy</option>
                  <option value="fr">Français</option>
                  <option value="en">English</option>
                </select>
              </label>

              <label class="field-group">
                <span class="micro-label">{{ t.onboarding.reminderTimeLabel }}</span>
                <input v-model="prefForm.reminder_time" type="time" class="form-input" />
              </label>

              <label class="field-group">
                <span class="micro-label">{{ t.onboarding.reminderLevelLabel }}</span>
                <select v-model.number="prefForm.reminder_level" class="form-input">
                  <option :value="1">1 — {{ t.reminders.level1Title }}</option>
                  <option :value="2">2 — {{ t.reminders.level2Title }}</option>
                  <option :value="3">3 — {{ t.reminders.level3Title }}</option>
                </select>
              </label>

              <button type="submit" class="btn-primary">
                {{ t.today.savePreferences }}
              </button>
            </form>

            <div class="settings-footer-actions">
              <button type="button" class="btn-ghost" @click="previewFocusLock">
                {{ t.today.testFocusLock }}
              </button>
              <button type="button" class="btn-ghost" @click="auth.logout()">
                {{ t.common.signOut }}
              </button>
            </div>
          </div>
        </ion-content>
      </ion-modal>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { IonContent, IonModal, IonPage } from '@ionic/vue';
import { ArrowRight, Flame, Moon, SlidersHorizontal, Sun } from 'lucide-vue-next';
import LanguageSwitcher from '@/components/LanguageSwitcher.vue';
import ScriptureHero from '@/components/ScriptureHero.vue';
import { useI18n } from '@/i18n/useI18n';
import { useAuthStore } from '@/stores/useAuthStore';
import { useManaStore } from '@/stores/useManaStore';
import type { PastorPersona, PreferredLanguage, ReminderLevel } from '@/types/models';

const router = useRouter();
const auth = useAuthStore();
const manaStore = useManaStore();
const { t, setLanguage, format, formatDate } = useI18n();

const settingsOpen = ref(false);
const settingsNotice = ref('');
const showOriginal = ref(false);

const prefForm = reactive<{
  pastor_persona: PastorPersona;
  custom_pastor_style: string;
  preferred_language: PreferredLanguage;
  reminder_time: string;
  reminder_level: ReminderLevel;
}>({
  pastor_persona: 'BRO',
  custom_pastor_style: '',
  preferred_language: 'mg',
  reminder_time: '07:00',
  reminder_level: 1,
});

const streakCount = computed(() => auth.user?.preferences.streak_count ?? 0);
const graceDays = computed(() => auth.user?.preferences.grace_days_available ?? 0);

const formattedDate = computed(() => {
  const iso = manaStore.todayMana?.date || new Date().toISOString().slice(0, 10);
  return formatDate(iso, {
    weekday: 'long',
    month: 'long',
    day: 'numeric',
  });
});

const explanationParagraphs = computed(() => {
  const mana = manaStore.todayMana;
  if (!mana) return [];
  const raw =
    showOriginal.value || !mana.display_explanation
      ? mana.mana_explanation
      : mana.display_explanation;
  return raw
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean);
});

onMounted(() => {
  void manaStore.loadTodayMana();
});

async function handleQuickLanguageChange(lang: PreferredLanguage) {
  if (!auth.isAuthenticated) return;
  try {
    await auth.updatePreferences({ preferred_language: lang });
    showOriginal.value = false;
    await manaStore.loadTodayMana();
  } catch {
    // Keep UI switched locally even if offline
  }
}

function openSettings() {
  if (auth.user) {
    prefForm.pastor_persona = auth.user.preferences.pastor_persona;
    prefForm.custom_pastor_style = auth.user.preferences.custom_pastor_style || '';
    prefForm.preferred_language = auth.user.preferences.preferred_language;
    prefForm.reminder_time = auth.user.preferences.reminder_time.slice(0, 5);
    prefForm.reminder_level = auth.user.preferences.reminder_level;
  }
  settingsNotice.value = '';
  settingsOpen.value = true;
}

async function saveSettings() {
  try {
    await auth.updatePreferences({
      pastor_persona: prefForm.pastor_persona,
      custom_pastor_style: prefForm.custom_pastor_style.trim(),
      preferred_language: prefForm.preferred_language,
      reminder_time: `${prefForm.reminder_time}:00`,
      reminder_level: prefForm.reminder_level,
    });
    showOriginal.value = false;
    await manaStore.loadTodayMana();
    settingsNotice.value = t.value.today.preferencesSaved;
  } catch (err) {
    settingsNotice.value =
      err instanceof Error ? err.message : t.value.today.preferencesError;
  }
}

function previewFocusLock() {
  settingsOpen.value = false;
  auth.triggerFocusLock();
}

async function goToPastor() {
  auth.markReadingCompleted();
  await router.push('/pastor');
}
</script>

<style scoped>
.today-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding-top: 6px;
  flex-wrap: wrap;
}

.date-stamp {
  margin: 4px 0 0;
  font-family: var(--font-serif);
  font-size: 1.2rem;
  color: var(--text-primary);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  border: 1px solid var(--border-hairline);
  background: transparent;
  color: var(--text-primary);
  cursor: pointer;
}

.icon-btn:hover {
  background: var(--bg-surface);
}

.devotional-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 32px;
}

.body-paragraph {
  margin: 0;
  font-size: 1rem;
  line-height: var(--leading-reading);
  color: var(--text-primary);
}

.today-footer {
  padding-top: 16px;
  border-top: 1px solid var(--border-hairline);
}

.full-cta {
  width: 100%;
  justify-content: space-between;
}

.empty-state {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.settings-sheet {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.sheet-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.sheet-title {
  margin: 4px 0 0;
  font-size: 1.45rem;
}

.form-stack {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.settings-footer-actions {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.char-counter {
  font-size: 0.74rem;
  color: var(--text-muted);
}

.style-textarea {
  resize: vertical;
  line-height: 1.55;
}

.adapted-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.text-toggle-btn {
  border: 0;
  background: transparent;
  padding: 4px 2px;
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--accent-primary);
  text-decoration: underline;
  text-underline-offset: 3px;
  cursor: pointer;
}
</style>
