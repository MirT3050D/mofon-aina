<template>
  <ion-page>
    <ion-content :fullscreen="true">
      <main class="editorial-container pastor-layout">
        <!-- Header: Persona badge + Finish & Save Card -->
        <header class="pastor-header">
          <div class="pastor-identity">
            <span class="monogram serif-display" aria-hidden="true">P</span>
            <div>
              <span class="micro-label">Pastoral Dialogue</span>
              <div class="persona-row">
                <span class="pill-terracotta">{{ personaLabel }}</span>
                <span v-if="pastorStore.activeSession?.mana" class="micro-label">
                  {{ pastorStore.activeSession.mana.reference }}
                </span>
              </div>
              <p v-if="customStyleNote" class="custom-style-note">
                “{{ customStyleNote }}”
              </p>
            </div>
          </div>

          <button
            type="button"
            class="btn-ghost"
            :disabled="!pastorStore.activeSession || pastorStore.finishing"
            @click="handleFinish"
          >
            <Check :size="15" :stroke-width="1.75" />
            {{ pastorStore.finishing ? 'Saving…' : 'Finish & Save Card' }}
          </button>
        </header>

        <hr class="hairline-divider" />

        <div v-if="pastorStore.statusNotice" class="status-banner">
          {{ pastorStore.statusNotice }}
        </div>

        <div v-if="pastorStore.pendingCount > 0 && pastorStore.isOnline" class="status-banner sage">
          Syncing {{ pastorStore.pendingCount }} queued reflection(s)…
        </div>

        <!-- Editorial Letter / Journal Dialogue Stream (Zero chat bubbles for Pastor) -->
        <section
          v-if="pastorStore.activeSession"
          class="dialogue-stream"
          aria-label="Pastoral conversation"
        >
          <article
            v-for="msg in pastorStore.activeSession.messages"
            :key="msg.id"
            :class="msg.role === 'model' ? 'pastor-turn reading-measure' : 'user-turn'"
          >
            <template v-if="msg.role === 'model'">
              <div class="turn-meta">
                <span class="serif-initial serif-display">P</span>
                <span class="micro-label">Pastor · {{ personaLabel }}</span>
              </div>
              <p
                v-for="(para, pIdx) in splitParagraphs(msg.content)"
                :key="pIdx"
                class="pastor-prose"
              >
                {{ para }}
              </p>
            </template>

            <template v-else>
              <p class="user-prose">{{ msg.content }}</p>
              <span v-if="msg.synced === false" class="micro-label queued-label">
                Queued offline
              </span>
            </template>
          </article>

          <!-- Saved Summary Card appears inline once finished -->
          <div v-if="pastorStore.activeSession.summary_card" class="saved-card-wrap">
            <SummaryCard
              :date="pastorStore.activeSession.mana.date"
              :reference="pastorStore.activeSession.mana.reference"
              :card="pastorStore.activeSession.summary_card"
              :clickable="false"
            />
          </div>
        </section>

        <div v-else class="surface-card">
          <p class="serif-display">Opening your quiet conversation…</p>
        </div>

        <!-- Reflection Starter Chips (shown before user's first reply) -->
        <div
          v-if="pastorStore.activeSession && !pastorStore.hasUserReplied"
          class="starter-chips"
        >
          <button
            v-for="chip in starterChips"
            :key="chip"
            type="button"
            class="starter-chip"
            @click="useChip(chip)"
          >
            {{ chip }}
          </button>
        </div>

        <!-- Auto-expanding Reflection Composer -->
        <form class="composer-bar" @submit.prevent="handleSend">
          <textarea
            ref="textareaEl"
            v-model="draft"
            rows="1"
            class="composer-textarea"
            placeholder="Write your reflection…"
            maxlength="2000"
            @input="autoGrow"
            @keydown.enter.exact.prevent="handleSend"
          />
          <button
            type="submit"
            class="btn-primary send-btn"
            :disabled="!draft.trim() || pastorStore.sending"
            aria-label="Send reflection"
          >
            <SendHorizontal :size="17" :stroke-width="1.75" />
          </button>
        </form>
      </main>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { IonContent, IonPage } from '@ionic/vue';
import { Check, SendHorizontal } from 'lucide-vue-next';
import SummaryCard from '@/components/SummaryCard.vue';
import { useAuthStore } from '@/stores/useAuthStore';
import { useManaStore } from '@/stores/useManaStore';
import { usePastorStore } from '@/stores/usePastorStore';

const auth = useAuthStore();
const manaStore = useManaStore();
const pastorStore = usePastorStore();

const draft = ref('');
const textareaEl = ref<HTMLTextAreaElement | null>(null);

const personaLabel = computed(() => {
  const persona = auth.user?.preferences.pastor_persona;
  if (persona === 'SHEPHERD') return 'Warm Shepherd';
  if (persona === 'COACH') return 'Direct Study Coach';
  return 'Big Brother';
});

const customStyleNote = computed(() => {
  const raw = (auth.user?.preferences.custom_pastor_style || '').trim();
  if (!raw) return '';
  return raw.length > 90 ? `${raw.slice(0, 87)}…` : raw;
});

const starterChips = computed(() => {
  const lang = auth.user?.preferences.preferred_language ?? 'mg';
  if (lang === 'fr') {
    return [
      'Ce verset rejoint une inquiétude que je porte cette semaine.',
      'Aide-moi à trouver un pas concret à vivre aujourd’hui.',
    ];
  }
  if (lang === 'en') {
    return [
      'This passage meets something heavy I am carrying this week.',
      'Help me turn this scripture into one concrete step today.',
    ];
  }
  return [
    'Mikasika zavatra mavesatra ao am-poko ity teny ity anio.',
    'Ampio aho hahita dingana tsotra azo ampiharina anio.',
  ];
});

function splitParagraphs(text: string): string[] {
  return text
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean);
}

function autoGrow() {
  const el = textareaEl.value;
  if (!el) return;
  el.style.height = 'auto';
  el.style.height = `${Math.min(el.scrollHeight, 140)}px`;
}

async function useChip(text: string) {
  draft.value = text;
  await handleSend();
}

async function handleSend() {
  const text = draft.value.trim();
  if (!text) return;
  draft.value = '';
  if (textareaEl.value) textareaEl.value.style.height = 'auto';
  await pastorStore.sendMessage(text);
}

async function handleFinish() {
  await pastorStore.finishAndSaveCard();
}

onMounted(async () => {
  if (!manaStore.todayMana) {
    await manaStore.loadTodayMana();
  }
  await pastorStore.openTodaySession(manaStore.todayMana ?? undefined);
});
</script>

<style scoped>
.pastor-layout {
  display: flex;
  flex-direction: column;
  min-height: 100%;
  gap: 14px;
}

.pastor-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.pastor-identity {
  display: flex;
  align-items: center;
  gap: 12px;
}

.monogram {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: 1px solid var(--border-hairline);
  background: var(--bg-surface);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1.1rem;
  color: var(--accent-primary);
}

.persona-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 3px;
}

.custom-style-note {
  margin: 5px 0 0;
  font-size: 0.8rem;
  font-style: italic;
  color: var(--text-muted);
  max-width: 42ch;
}

.dialogue-stream {
  display: flex;
  flex-direction: column;
  gap: 24px;
  flex: 1;
  padding-bottom: 12px;
}

/* Editorial Pastor turn directly on --bg-canvas, zero chat bubble border */
.pastor-turn {
  width: 100%;
  padding: 2px 0;
}

.turn-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.serif-initial {
  font-size: 1rem;
  font-weight: 600;
  color: var(--accent-primary);
}

.pastor-prose {
  margin: 0 0 12px;
  font-size: 1rem;
  line-height: 1.75;
  color: var(--text-primary);
}

.pastor-prose:last-child {
  margin-bottom: 0;
}

/* Indented right-aligned User block on --bg-surface with 1px hairline border */
.user-turn {
  align-self: flex-end;
  max-width: 82%;
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 12px;
  padding: 13px 16px;
}

.user-prose {
  margin: 0;
  font-size: 0.95rem;
  line-height: 1.65;
  color: var(--text-primary);
  white-space: pre-wrap;
}

.queued-label {
  display: block;
  margin-top: 6px;
  color: var(--accent-primary);
}

.saved-card-wrap {
  margin-top: 8px;
}

.starter-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.starter-chip {
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 999px;
  padding: 8px 14px;
  font-family: var(--font-sans);
  font-size: 0.82rem;
  color: var(--text-primary);
  cursor: pointer;
  text-align: left;
}

.starter-chip:hover {
  border-color: var(--accent-primary);
}

.composer-bar {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--border-hairline);
}

.composer-textarea {
  flex: 1;
  resize: none;
  background: var(--bg-elevated);
  color: var(--text-primary);
  border: 1px solid var(--border-hairline);
  border-radius: 12px;
  padding: 12px 14px;
  font-family: var(--font-sans);
  font-size: 0.95rem;
  line-height: 1.5;
  outline: none;
}

.composer-textarea:focus {
  border-color: var(--accent-primary);
}

.send-btn {
  padding: 12px 14px;
  flex-shrink: 0;
}
</style>
