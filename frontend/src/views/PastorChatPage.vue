<template>
  <ion-page>
    <ion-content ref="contentEl" :fullscreen="true">
      <main class="editorial-container pastor-layout">
        <!-- Header: Persona badge + Finish & Save Card -->
        <header class="pastor-header">
          <div class="pastor-identity">
            <span class="monogram serif-display" aria-hidden="true">{{ pastorInitial }}</span>
            <div>
              <span class="micro-label">{{ t.pastor.dialogueHeading }}</span>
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
            {{ pastorStore.finishing ? t.pastor.saving : t.pastor.finishAndSave }}
          </button>
        </header>

        <hr class="hairline-divider" />

        <div v-if="pastorStore.statusNotice" class="status-banner">
          {{ pastorStore.statusNotice }}
        </div>

        <div v-if="pastorStore.pendingCount > 0 && pastorStore.isOnline" class="status-banner sage">
          {{ format(t.common.syncingPending, { count: pastorStore.pendingCount }) }}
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
                <span
                  class="serif-initial serif-display"
                  :data-initial="pastorInitial"
                  aria-hidden="true"
                />
                <span class="micro-label">{{ t.common.pastor }} · {{ personaLabel }}</span>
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
                {{ t.pastor.queuedOffline }}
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
          <p class="serif-display">{{ t.pastor.openingConversation }}</p>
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
      </main>
    </ion-content>

    <!-- Docked Reflection Composer (outside IonContent so typing never jumps scroll) -->
    <ion-footer class="composer-footer ion-no-border">
      <form class="composer-bar" @submit.prevent="handleSend">
        <textarea
          ref="textareaEl"
          v-model="draft"
          rows="1"
          class="composer-textarea"
          :placeholder="t.pastor.composerPlaceholder"
          maxlength="2000"
          @input="autoGrow"
          @focus="scrollToBottom"
          @keydown.enter.exact.prevent="handleSend"
        />
        <button
          type="submit"
          class="btn-primary send-btn"
          :disabled="!draft.trim() || pastorStore.sending"
          :aria-label="t.pastor.sendAriaLabel"
        >
          <SendHorizontal :size="17" :stroke-width="1.75" />
        </button>
      </form>
    </ion-footer>
  </ion-page>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue';
import { IonContent, IonFooter, IonPage } from '@ionic/vue';
import { Check, SendHorizontal } from 'lucide-vue-next';
import SummaryCard from '@/components/SummaryCard.vue';
import { useI18n } from '@/i18n/useI18n';
import { useAuthStore } from '@/stores/useAuthStore';
import { useManaStore } from '@/stores/useManaStore';
import { usePastorStore } from '@/stores/usePastorStore';

const auth = useAuthStore();
const manaStore = useManaStore();
const pastorStore = usePastorStore();
const { t, format } = useI18n();

const draft = ref('');
const textareaEl = ref<HTMLTextAreaElement | null>(null);
const contentEl = ref<InstanceType<typeof IonContent> | null>(null);

const personaLabel = computed(() => {
  const persona = auth.user?.preferences.pastor_persona ?? 'BRO';
  return t.value.personas[persona].short;
});

const pastorInitial = computed(() =>
  t.value.common.pastor.charAt(0).toUpperCase()
);

const customStyleNote = computed(() => {
  const raw = (auth.user?.preferences.custom_pastor_style || '').trim();
  if (!raw) return '';
  return raw.length > 90 ? `${raw.slice(0, 87)}…` : raw;
});

const starterChips = computed(() => [
  t.value.pastor.starterChip1,
  t.value.pastor.starterChip2,
]);

function splitParagraphs(text: string): string[] {
  return text
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean);
}

async function scrollToBottom() {
  await nextTick();
  const ionEl = contentEl.value?.$el as { scrollToBottom?: (duration?: number) => Promise<void> } | undefined;
  if (ionEl?.scrollToBottom) {
    await ionEl.scrollToBottom(180);
  }
}

function autoGrow() {
  const el = textareaEl.value;
  if (!el) return;
  const prevScrollTop = el.scrollTop;
  el.style.height = 'auto';
  const nextHeight = Math.min(el.scrollHeight, 150);
  el.style.height = `${nextHeight}px`;
  // Keep caret line visible when text overflows max-height
  if (el.scrollHeight > 150 && el.selectionStart === el.value.length) {
    el.scrollTop = el.scrollHeight;
  } else {
    el.scrollTop = prevScrollTop;
  }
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
  await scrollToBottom();
}

async function handleFinish() {
  await pastorStore.finishAndSaveCard();
  await scrollToBottom();
}

watch(
  () => pastorStore.activeSession?.messages.length ?? 0,
  () => {
    void scrollToBottom();
  }
);

onMounted(async () => {
  if (!manaStore.todayMana) {
    await manaStore.loadTodayMana();
  }
  await pastorStore.openTodaySession(manaStore.todayMana ?? undefined);
  await scrollToBottom();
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
  user-select: none;
}

.serif-initial::before {
  content: attr(data-initial);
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

.composer-footer {
  background: var(--bg-canvas);
  border-top: 1px solid var(--border-hairline);
  padding: 10px 20px calc(12px + env(safe-area-inset-bottom, 0px));
}

.composer-bar {
  max-width: 640px;
  margin: 0 auto;
  display: flex;
  align-items: flex-end;
  gap: 10px;
}

.composer-textarea {
  flex: 1;
  resize: none;
  max-height: 150px;
  overflow-y: auto;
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
