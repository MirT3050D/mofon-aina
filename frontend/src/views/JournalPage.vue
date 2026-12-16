<template>
  <ion-page>
    <ion-content :fullscreen="true">
      <main class="editorial-container">
        <header class="journal-header">
          <span class="micro-label">{{ t.journal.eyebrow }}</span>
          <h1 class="journal-title serif-display">{{ t.journal.title }}</h1>
          <p class="journal-sub">
            {{ t.journal.subtitle }}
          </p>
        </header>

        <hr class="hairline-divider" />

        <section v-if="completedSessions.length" class="card-timeline">
          <SummaryCard
            v-for="item in completedSessions"
            :key="item.id"
            :date="item.mana.date"
            :reference="item.mana.reference"
            :card="item.summary_card!"
            @select="openArchive(item.id)"
          />
        </section>

        <div v-else class="surface-card empty-journal">
          <p class="serif-display empty-heading">{{ t.journal.emptyHeading }}</p>
          <p class="empty-copy">
            {{ t.journal.emptyCopyBefore }}<strong>{{ t.journal.emptyCopyHighlight }}</strong>{{ t.journal.emptyCopyAfter }}
          </p>
        </div>
      </main>

      <!-- Archived Conversation Bottom Sheet -->
      <ion-modal
        :is-open="sheetOpen"
        :initial-breakpoint="0.82"
        :breakpoints="[0, 0.55, 0.82, 0.96]"
        @didDismiss="sheetOpen = false"
      >
        <ion-content>
          <div v-if="selectedSession" class="editorial-container archive-sheet">
            <header class="sheet-top">
              <div>
                <span class="micro-label">{{ selectedSession.mana.date }}</span>
                <h2 class="serif-display sheet-ref">{{ selectedSession.mana.reference }}</h2>
              </div>
              <button type="button" class="btn-ghost" @click="sheetOpen = false">
                {{ t.common.close }}
              </button>
            </header>

            <blockquote class="archive-verse serif-display">
              {{ selectedSession.mana.verse_text }}
            </blockquote>

            <hr class="hairline-divider" />

            <div class="archive-dialogue">
              <div
                v-for="msg in selectedSession.messages"
                :key="msg.id"
                :class="msg.role === 'model' ? 'archive-pastor' : 'archive-user'"
              >
                <span class="micro-label">{{ msg.role === 'model' ? t.common.pastor : t.common.you }}</span>
                <p class="archive-text">{{ msg.content }}</p>
              </div>
            </div>
          </div>
        </ion-content>
      </ion-modal>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { IonContent, IonModal, IonPage } from '@ionic/vue';
import SummaryCard from '@/components/SummaryCard.vue';
import { useI18n } from '@/i18n/useI18n';
import { usePastorStore } from '@/stores/usePastorStore';
import type { MeditationSession } from '@/types/models';

const pastorStore = usePastorStore();
const { t } = useI18n();

const sheetOpen = ref(false);
const selectedSession = ref<MeditationSession | null>(null);

const completedSessions = computed(() =>
  pastorStore.journalSessions.filter((s) => s.summary_card !== null)
);

async function openArchive(sessionId: string) {
  const detail = await pastorStore.fetchSessionDetail(sessionId);
  if (detail) {
    selectedSession.value = detail;
    sheetOpen.value = true;
  }
}

onMounted(() => {
  void pastorStore.loadJournal();
});
</script>

<style scoped>
.journal-header {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.journal-title {
  margin: 0;
  font-size: 1.85rem;
  font-weight: 500;
}

.journal-sub {
  margin: 0;
  font-size: 0.92rem;
  color: var(--text-muted);
  line-height: 1.55;
}

.card-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.empty-journal {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.empty-heading {
  margin: 0;
  font-size: 1.25rem;
}

.empty-copy {
  margin: 0;
  font-size: 0.92rem;
  color: var(--text-muted);
  line-height: 1.6;
}

.archive-sheet {
  padding-top: 24px;
}

.sheet-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.sheet-ref {
  margin: 4px 0 0;
  font-size: 1.4rem;
}

.archive-verse {
  margin: 0;
  padding-left: 14px;
  border-left: 2px solid var(--accent-primary);
  font-size: 1.05rem;
  line-height: 1.7;
  color: var(--text-muted);
}

.archive-dialogue {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.archive-pastor {
  padding: 4px 0;
}

.archive-user {
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 12px;
  padding: 12px 14px;
}

.archive-text {
  margin: 6px 0 0;
  font-size: 0.94rem;
  line-height: 1.65;
  white-space: pre-wrap;
}
</style>
