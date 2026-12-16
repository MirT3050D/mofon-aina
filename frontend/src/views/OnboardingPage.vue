<template>
  <ion-page>
    <ion-content :fullscreen="true">
      <main class="editorial-container onboarding-wrap">
        <header class="brand-header">
          <div class="brand-top-row">
            <span class="micro-label">Mana Isan'andro</span>
            <LanguageSwitcher @change="onLanguageSwitch" />
          </div>
          <h1 class="brand-title serif-display">Mofon'Aina</h1>
          <p class="brand-subtitle reading-measure">
            {{ t.onboarding.subtitle }}
          </p>
        </header>

        <div class="mode-switch" role="tablist">
          <button
            type="button"
            class="mode-btn"
            :class="{ active: mode === 'register' }"
            @click="mode = 'register'"
          >
            {{ t.onboarding.beginJournal }}
          </button>
          <button
            type="button"
            class="mode-btn"
            :class="{ active: mode === 'login' }"
            @click="mode = 'login'"
          >
            {{ t.onboarding.signIn }}
          </button>
        </div>

        <div v-if="errorMessage" class="status-banner" role="alert">
          {{ errorMessage }}
        </div>

        <!-- Sign In Form -->
        <form v-if="mode === 'login'" class="surface-card form-stack" @submit.prevent="handleLogin">
          <label class="field-group">
            <span class="micro-label">{{ t.onboarding.username }}</span>
            <input
              v-model.trim="loginForm.username"
              type="text"
              class="form-input"
              required
              autocomplete="username"
            />
          </label>

          <label class="field-group">
            <span class="micro-label">{{ t.onboarding.password }}</span>
            <input
              v-model="loginForm.password"
              type="password"
              class="form-input"
              required
              autocomplete="current-password"
            />
          </label>

          <button type="submit" class="btn-primary full-width" :disabled="auth.loading">
            {{ auth.loading ? t.onboarding.openingJournal : t.onboarding.signInCta }}
          </button>
        </form>

        <!-- Dynamic Generational Onboarding + Register Form -->
        <form v-else class="surface-card form-stack" @submit.prevent="handleRegister">
          <div class="grid-two">
            <label class="field-group">
              <span class="micro-label">{{ t.onboarding.username }}</span>
              <input
                v-model.trim="regForm.username"
                type="text"
                class="form-input"
                placeholder="e.g. hery.mana"
                required
                autocomplete="username"
              />
            </label>

            <label class="field-group">
              <span class="micro-label">{{ t.onboarding.firstName }}</span>
              <input
                v-model.trim="regForm.first_name"
                type="text"
                class="form-input"
                :placeholder="t.onboarding.optional"
              />
            </label>
          </div>

          <label class="field-group">
            <span class="micro-label">{{ t.onboarding.passwordRegisterLabel }}</span>
            <input
              v-model="regForm.password"
              type="password"
              class="form-input"
              minlength="12"
              maxlength="128"
              required
              autocomplete="new-password"
              :placeholder="t.onboarding.passwordPlaceholder"
            />
          </label>

          <label class="field-group">
            <span class="micro-label">{{ t.onboarding.birthDateLabel }}</span>
            <input v-model="regForm.birth_date" type="date" class="form-input" />
            <span class="tier-caption">
              {{ t.ageTiers.label }}
              <strong>{{ ageTierLabel }}</strong>
            </span>
          </label>

          <hr class="hairline-divider" />

          <div class="field-group">
            <span class="micro-label">{{ t.onboarding.personaQuickLabel }}</span>
            <div class="option-stack">
              <button
                v-for="item in personaOptions"
                :key="item.value"
                type="button"
                class="choice-card"
                :class="{ selected: regForm.pastor_persona === item.value }"
                @click="regForm.pastor_persona = item.value"
              >
                <strong>{{ item.title }}</strong>
                <span>{{ item.desc }}</span>
              </button>
            </div>
          </div>

          <label class="field-group">
            <div class="label-row">
              <span class="micro-label">{{ t.onboarding.customStyleLabel }}</span>
              <span class="char-counter">{{ regForm.custom_pastor_style.length }} / 280</span>
            </div>
            <textarea
              v-model="regForm.custom_pastor_style"
              rows="3"
              maxlength="280"
              class="form-input style-textarea"
              :placeholder="t.onboarding.customStylePlaceholder"
            />
          </label>

          <div class="grid-two">
            <label class="field-group">
              <span class="micro-label">{{ t.onboarding.languageLabel }}</span>
              <select
                v-model="regForm.preferred_language"
                class="form-input"
                @change="setLanguage(regForm.preferred_language)"
              >
                <option value="mg">Malagasy</option>
                <option value="fr">Français</option>
                <option value="en">English</option>
              </select>
            </label>

            <label class="field-group">
              <span class="micro-label">{{ t.onboarding.reminderTimeLabel }}</span>
              <input v-model="regForm.reminder_time" type="time" class="form-input" />
            </label>
          </div>

          <div class="field-group">
            <span class="micro-label">{{ t.onboarding.reminderLevelLabel }}</span>
            <div class="option-stack">
              <button
                v-for="lvl in reminderOptions"
                :key="lvl.value"
                type="button"
                class="choice-card"
                :class="{ selected: regForm.reminder_level === lvl.value }"
                @click="regForm.reminder_level = lvl.value"
              >
                <strong>{{ lvl.title }}</strong>
                <span>{{ lvl.desc }}</span>
              </button>
            </div>
          </div>

          <button type="submit" class="btn-primary full-width" :disabled="auth.loading">
            {{ auth.loading ? t.onboarding.preparingJournal : t.onboarding.openTodaysMana }}
          </button>
        </form>
      </main>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { IonContent, IonPage } from '@ionic/vue';
import LanguageSwitcher from '@/components/LanguageSwitcher.vue';
import { useI18n } from '@/i18n/useI18n';
import { computeAgeTierFromBirthDate, useAuthStore } from '@/stores/useAuthStore';
import type { PastorPersona, PreferredLanguage, ReminderLevel } from '@/types/models';

const router = useRouter();
const auth = useAuthStore();
const { t, language, setLanguage } = useI18n();

const mode = ref<'register' | 'login'>('register');
const errorMessage = ref('');

const loginForm = reactive({
  username: '',
  password: '',
});

const regForm = reactive<{
  username: string;
  first_name: string;
  password: string;
  birth_date: string;
  pastor_persona: PastorPersona;
  custom_pastor_style: string;
  preferred_language: PreferredLanguage;
  reminder_time: string;
  reminder_level: ReminderLevel;
}>({
  username: '',
  first_name: '',
  password: '',
  birth_date: '',
  pastor_persona: 'BRO',
  custom_pastor_style: '',
  preferred_language: language.value,
  reminder_time: '07:00',
  reminder_level: 1,
});

const personaOptions = computed(() => [
  { value: 'BRO' as PastorPersona, ...t.value.personas.BRO },
  { value: 'SHEPHERD' as PastorPersona, ...t.value.personas.SHEPHERD },
  { value: 'COACH' as PastorPersona, ...t.value.personas.COACH },
]);

const reminderOptions = computed(() => [
  {
    value: 1 as ReminderLevel,
    title: `1 · ${t.value.reminders.level1Title}`,
    desc: t.value.reminders.level1Desc,
  },
  {
    value: 2 as ReminderLevel,
    title: `2 · ${t.value.reminders.level2Title}`,
    desc: t.value.reminders.level2Desc,
  },
  {
    value: 3 as ReminderLevel,
    title: `3 · ${t.value.reminders.level3Title}`,
    desc: t.value.reminders.level3Desc,
  },
]);

const ageTierLabel = computed(() => {
  const tier = computeAgeTierFromBirthDate(regForm.birth_date || null);
  return t.value.ageTiers[tier];
});

function onLanguageSwitch(code: PreferredLanguage) {
  regForm.preferred_language = code;
}

async function handleLogin() {
  errorMessage.value = '';
  try {
    await auth.login(loginForm.username, loginForm.password);
    await router.replace('/today');
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t.value.onboarding.signInError;
  }
}

async function handleRegister() {
  errorMessage.value = '';
  try {
    await auth.register({
      username: regForm.username,
      first_name: regForm.first_name,
      password: regForm.password,
      birth_date: regForm.birth_date || null,
      pastor_persona: regForm.pastor_persona,
      custom_pastor_style: regForm.custom_pastor_style.trim(),
      preferred_language: regForm.preferred_language,
      reminder_time: `${regForm.reminder_time}:00`,
      reminder_level: regForm.reminder_level,
    });
    await router.replace('/today');
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t.value.onboarding.registerError;
  }
}
</script>

<style scoped>
.onboarding-wrap {
  padding-top: 32px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.brand-header {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.brand-top-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.brand-title {
  margin: 0;
  font-size: 2.3rem;
  font-weight: 500;
  color: var(--text-primary);
}

.brand-subtitle {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.96rem;
}

.mode-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  padding: 4px;
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 12px;
}

.mode-btn {
  border: 0;
  background: transparent;
  color: var(--text-muted);
  padding: 10px 12px;
  border-radius: 9px;
  font-family: var(--font-sans);
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
}

.mode-btn.active {
  background: var(--bg-elevated);
  color: var(--text-primary);
  border: 1px solid var(--border-hairline);
}

.form-stack {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.grid-two {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 14px;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.tier-caption {
  font-size: 0.82rem;
  color: var(--text-muted);
}

.option-stack {
  display: grid;
  gap: 8px;
}

.choice-card {
  text-align: left;
  background: var(--bg-elevated);
  border: 1px solid var(--border-hairline);
  border-radius: 12px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 3px;
  cursor: pointer;
  color: var(--text-primary);
}

.choice-card strong {
  font-size: 0.9rem;
  font-weight: 600;
}

.choice-card span {
  font-size: 0.82rem;
  color: var(--text-muted);
  line-height: 1.45;
}

.choice-card.selected {
  border-color: var(--accent-primary);
  background: var(--accent-terracotta-soft);
}

.full-width {
  width: 100%;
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
</style>
