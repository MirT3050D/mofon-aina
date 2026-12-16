<template>
  <ion-page>
    <ion-content :fullscreen="true">
      <main class="editorial-container game-layout">
        <header class="game-header">
          <div>
            <span class="micro-label">{{ t.game.eyebrow }}</span>
            <h1 class="game-title serif-display">{{ t.game.title }}</h1>
          </div>
          <span class="pill-sage">
            <Award :size="15" :stroke-width="1.75" />
            {{ masteryScore }} {{ t.common.pts }}
          </span>
        </header>

        <!-- Level Selector Segmented Control -->
        <div class="level-segmented" role="tablist" aria-label="Game difficulty level">
          <button
            v-for="item in levels"
            :key="item.value"
            type="button"
            class="seg-btn"
            :class="{ active: level === item.value }"
            @click="level = item.value"
          >
            {{ item.label }}
          </button>
        </div>

        <VerseGameBoard
          v-if="currentPuzzle"
          :puzzle="currentPuzzle"
          @completed="handleCompleted"
          @next="nextVerse"
        />

        <div v-else class="surface-card">
          <p class="serif-display">{{ t.game.emptyDeck }}</p>
        </div>
      </main>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { IonContent, IonPage } from '@ionic/vue';
import { Award } from 'lucide-vue-next';
import VerseGameBoard from '@/components/VerseGameBoard.vue';
import { db } from '@/db/dexie';
import { useI18n } from '@/i18n/useI18n';
import { apiRequest } from '@/services/api';
import { buildVersePuzzle, type GameLevel } from '@/services/verseGame';
import type { DailyMana } from '@/types/models';

const { t } = useI18n();

const levels = computed<Array<{ value: GameLevel; label: string }>>(() => [
  { value: 1, label: t.value.game.level1 },
  { value: 2, label: t.value.game.level2 },
  { value: 3, label: t.value.game.level3 },
]);

const level = ref<GameLevel>(1);
const verses = ref<Array<{ id: string; reference: string; verse_text: string }>>([]);
const verseCursor = ref(0);
const masteryScore = ref(0);

const currentVerse = computed(() => verses.value[verseCursor.value] ?? null);

const currentPuzzle = computed(() => {
  if (!currentVerse.value) return null;
  return buildVersePuzzle(
    currentVerse.value.reference,
    currentVerse.value.verse_text,
    level.value
  );
});

async function loadDeck() {
  // Offline Dexie-first pool
  const localPool = await db.gameVerses.orderBy('date').reverse().toArray();
  if (localPool.length) {
    verses.value = localPool;
  }

  try {
    const [remoteVerses, progress] = await Promise.all([
      apiRequest<DailyMana[]>('/game/verses/'),
      apiRequest<{ total_score: number }>('/game/progress/'),
    ]);
    if (remoteVerses.length) {
      verses.value = remoteVerses;
      await db.gameVerses.bulkPut(
        remoteVerses.map((v) => ({
          id: v.id,
          date: v.date,
          reference: v.reference,
          verse_text: v.verse_text,
        }))
      );
    }
    masteryScore.value = progress.total_score;
  } catch {
    // Stay functional offline using Dexie verse pool
  }
}

async function handleCompleted(score: number) {
  masteryScore.value += score;
  if (!currentVerse.value) return;
  try {
    await apiRequest('/game/progress/', {
      method: 'POST',
      body: {
        mana: currentVerse.value.id,
        level: level.value,
        score,
      },
    });
  } catch {
    // Score still reflected locally when offline
  }
}

function nextVerse() {
  if (!verses.value.length) return;
  verseCursor.value = (verseCursor.value + 1) % verses.value.length;
}

onMounted(() => {
  void loadDeck();
});
</script>

<style scoped>
.game-layout {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.game-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.game-title {
  margin: 4px 0 0;
  font-size: 1.85rem;
  font-weight: 500;
}

.level-segmented {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 6px;
  padding: 4px;
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 12px;
}

.seg-btn {
  border: 0;
  background: transparent;
  color: var(--text-muted);
  padding: 9px 8px;
  border-radius: 9px;
  font-family: var(--font-sans);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
}

.seg-btn.active {
  background: var(--bg-elevated);
  color: var(--accent-primary);
  border: 1px solid var(--border-hairline);
}
</style>
