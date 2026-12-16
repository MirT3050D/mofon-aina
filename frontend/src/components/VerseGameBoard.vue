<template>
  <div class="verse-board">
    <header class="board-header">
      <span class="pill-terracotta">{{ puzzle.reference }}</span>
      <span class="micro-label">{{ t.game.levelPrefix }} {{ puzzle.level }}</span>
    </header>

    <!-- Verse display with tactile underlined blanks -->
    <p class="verse-display serif-display reading-measure">
      <template v-for="(token, idx) in puzzle.tokens" :key="token.index">
        <span class="verse-token">
          <template v-if="token.leadingPunct">{{ token.leadingPunct }}</template>
          <button
            v-if="token.isBlank && puzzle.level === 2"
            type="button"
            class="tactile-blank tile-slot"
            :class="{ filled: Boolean(filledByToken[token.index]), correct: solved }"
            @click="removeTile(token.index)"
          >
            {{ filledByToken[token.index] || '______' }}
          </button>
          <span
            v-else-if="token.isBlank"
            class="tactile-blank"
            :class="{ filled: Boolean(filledByToken[token.index]), correct: solved }"
          >
            {{ filledByToken[token.index] || '______' }}
          </span>
          <template v-else>{{ token.clean }}</template>
          <template v-if="token.trailingPunct">{{ token.trailingPunct }}</template>
        </span><template v-if="idx < puzzle.tokens.length - 1">{{ ' ' }}</template>
      </template>
    </p>

    <!-- Level 1: 4 tactile choice buttons -->
    <div v-if="puzzle.level === 1 && !solved" class="choice-grid">
      <button
        v-for="option in puzzle.choices"
        :key="option"
        type="button"
        class="tile-button"
        @click="submitLevel1Choice(option)"
      >
        {{ option }}
      </button>
    </div>

    <!-- Level 2: Scrambled word tiles that snap into blanks -->
    <div v-if="puzzle.level === 2 && !solved" class="tiles-section">
      <p class="micro-label">{{ t.game.tapWordsOrder }}</p>
      <div class="tile-bank">
        <button
          v-for="(word, idx) in puzzle.choices"
          :key="`${word}-${idx}`"
          type="button"
          class="tile-button"
          :disabled="usedTileIndices.has(idx)"
          @click="placeTile(idx, word)"
        >
          {{ word }}
        </button>
      </div>
      <div class="board-actions">
        <button type="button" class="btn-ghost" @click="resetBoard">
          <RotateCcw :size="15" :stroke-width="1.6" />
          {{ t.game.reset }}
        </button>
        <button
          type="button"
          class="btn-primary"
          :disabled="Object.keys(filledByToken).length < puzzle.blankIndices.length"
          @click="checkLevel2"
        >
          {{ t.game.checkVerse }}
        </button>
      </div>
    </div>

    <!-- Level 3: Direct accent-tolerant recall inputs -->
    <form
      v-if="puzzle.level === 3 && !solved"
      class="recall-form"
      @submit.prevent="checkLevel3"
    >
      <p class="micro-label">
        {{ t.game.recallHint }}
      </p>
      <div class="recall-inputs">
        <label
          v-for="(tokenIdx, pos) in puzzle.blankIndices"
          :key="tokenIdx"
          class="recall-field"
        >
          <span class="micro-label">{{ t.game.blankLabel }} {{ pos + 1 }}</span>
          <input
            v-model="recallInputs[tokenIdx]"
            type="text"
            class="form-input"
            :placeholder="`${t.game.wordPlaceholder} ${pos + 1}`"
            autocomplete="off"
          />
        </label>
      </div>
      <div class="board-actions">
        <button type="submit" class="btn-primary">{{ t.game.verifyRecall }}</button>
      </div>
    </form>

    <!-- Feedback banner -->
    <div v-if="feedback" class="status-banner" :class="{ sage: solved }">
      {{ feedback }}
    </div>

    <div v-if="solved" class="board-actions">
      <button type="button" class="btn-primary" @click="$emit('next')">
        {{ t.game.nextVerse }}
        <ArrowRight :size="16" :stroke-width="1.75" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue';
import { Haptics, ImpactStyle } from '@capacitor/haptics';
import { ArrowRight, RotateCcw } from 'lucide-vue-next';
import { useI18n } from '@/i18n/useI18n';
import {
  isRecallMatch,
  normalizeForRecall,
  scoreLevel,
  type VersePuzzle,
} from '@/services/verseGame';

const { t, format } = useI18n();

const props = defineProps<{
  puzzle: VersePuzzle;
}>();

const emit = defineEmits<{
  (e: 'completed', score: number): void;
  (e: 'next'): void;
}>();

const filledByToken = reactive<Record<number, string>>({});
const tileIndexByToken = reactive<Record<number, number>>({});
const usedTileIndices = ref<Set<number>>(new Set());
const recallInputs = reactive<Record<number, string>>({});
const attempts = ref(0);
const solved = ref(false);
const feedback = ref('');

function triggerHaptic() {
  void Haptics.impact({ style: ImpactStyle.Light }).catch(() => {
    // Web browser fallback: ignore if native haptics unavailable
  });
}

function resetBoard() {
  for (const key of Object.keys(filledByToken)) delete filledByToken[Number(key)];
  for (const key of Object.keys(tileIndexByToken)) delete tileIndexByToken[Number(key)];
  for (const key of Object.keys(recallInputs)) delete recallInputs[Number(key)];
  usedTileIndices.value = new Set();
  attempts.value = 0;
  solved.value = false;
  feedback.value = '';
}

watch(
  () => props.puzzle,
  () => resetBoard(),
  { immediate: true }
);

function completePuzzle() {
  solved.value = true;
  const earned = scoreLevel(props.puzzle.level, attempts.value);
  feedback.value = format(t.value.game.wellRemembered, { score: earned });
  triggerHaptic();
  emit('completed', earned);
}

function submitLevel1Choice(choice: string) {
  attempts.value += 1;
  const blankIdx = props.puzzle.blankIndices[0];
  const expected = props.puzzle.answerWords[0];
  if (normalizeForRecall(choice) === normalizeForRecall(expected)) {
    filledByToken[blankIdx] = expected;
    completePuzzle();
  } else {
    feedback.value = t.value.game.wrongChoice;
    triggerHaptic();
  }
}

function placeTile(tileIdx: number, word: string) {
  const nextBlank = props.puzzle.blankIndices.find((idx) => !filledByToken[idx]);
  if (nextBlank === undefined) return;
  filledByToken[nextBlank] = word;
  tileIndexByToken[nextBlank] = tileIdx;
  const nextUsed = new Set(usedTileIndices.value);
  nextUsed.add(tileIdx);
  usedTileIndices.value = nextUsed;
  feedback.value = '';
  triggerHaptic();
}

function removeTile(tokenIdx: number) {
  if (solved.value || !filledByToken[tokenIdx]) return;
  const tileIdx = tileIndexByToken[tokenIdx];
  delete filledByToken[tokenIdx];
  delete tileIndexByToken[tokenIdx];
  if (tileIdx !== undefined) {
    const nextUsed = new Set(usedTileIndices.value);
    nextUsed.delete(tileIdx);
    usedTileIndices.value = nextUsed;
  }
}

function checkLevel2() {
  attempts.value += 1;
  const allMatch = props.puzzle.blankIndices.every((tokenIdx, pos) => {
    const given = filledByToken[tokenIdx] || '';
    const expected = props.puzzle.answerWords[pos];
    return normalizeForRecall(given) === normalizeForRecall(expected);
  });
  if (allMatch) {
    completePuzzle();
  } else {
    feedback.value = t.value.game.wrongTiles;
    triggerHaptic();
  }
}

function checkLevel3() {
  attempts.value += 1;
  let allCorrect = true;
  props.puzzle.blankIndices.forEach((tokenIdx, pos) => {
    const given = recallInputs[tokenIdx] || '';
    const expected = props.puzzle.answerWords[pos];
    if (isRecallMatch(expected, given)) {
      filledByToken[tokenIdx] = expected;
    } else {
      allCorrect = false;
    }
  });
  if (allCorrect) {
    completePuzzle();
  } else {
    feedback.value = t.value.game.wrongRecall;
    triggerHaptic();
  }
}
</script>

<style scoped>
.verse-board {
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 16px;
  padding: 22px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.board-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.verse-display {
  margin: 0;
  font-size: 1.25rem;
  line-height: 1.9;
  color: var(--text-primary);
  word-spacing: 0.04em;
}

.verse-token {
  white-space: nowrap;
}

.tactile-blank {
  display: inline-block;
  min-width: 78px;
  text-align: center;
  padding: 0 8px;
  margin: 0 2px;
  border-bottom: 2px solid var(--accent-primary);
  color: var(--accent-primary);
  font-family: var(--font-sans);
  font-size: 0.95rem;
  font-weight: 600;
  background: transparent;
  border-top: 0;
  border-left: 0;
  border-right: 0;
}

.tactile-blank.tile-slot {
  cursor: pointer;
}

.tactile-blank.filled {
  background: var(--bg-elevated);
  border-radius: 6px 6px 0 0;
}

.tactile-blank.correct {
  border-bottom-color: var(--accent-sage);
  color: var(--accent-sage);
}

.choice-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.tile-bank {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 8px;
}

.tile-button {
  background: var(--bg-elevated);
  color: var(--text-primary);
  border: 1px solid var(--border-hairline);
  border-radius: 12px;
  padding: 12px 16px;
  font-family: var(--font-sans);
  font-size: 0.95rem;
  font-weight: 500;
  cursor: pointer;
  transition: border-color 0.15s ease, opacity 0.15s ease;
}

.tile-button:hover:not(:disabled) {
  border-color: var(--accent-primary);
}

.tile-button:disabled {
  opacity: 0.35;
  cursor: default;
}

.recall-inputs {
  display: grid;
  gap: 12px;
  margin: 10px 0 14px;
}

.recall-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.board-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 12px;
}
</style>
