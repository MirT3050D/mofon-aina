<template>
  <article
    class="summary-index-card"
    :class="{ interactive: clickable }"
    :tabindex="clickable ? 0 : undefined"
    :role="clickable ? 'button' : undefined"
    @click="clickable && $emit('select')"
    @keydown.enter="clickable && $emit('select')"
  >
    <header class="card-header">
      <span class="micro-label">{{ formattedDate }}</span>
      <span class="pill-terracotta">{{ reference }}</span>
    </header>

    <h3 class="card-title serif-display">{{ card.title }}</h3>

    <div class="card-section">
      <span class="micro-label">Core Takeaway</span>
      <p class="card-body">{{ card.core_lesson }}</p>
    </div>

    <div class="card-section">
      <span class="micro-label">Today's Step</span>
      <p class="card-body">{{ card.action_step }}</p>
    </div>

    <hr class="hairline-divider compact" />

    <p class="card-prayer serif-display">“{{ card.prayer }}”</p>

    <footer v-if="clickable" class="card-footer">
      <span class="micro-label">Tap to read archived conversation</span>
      <BookOpen :size="15" :stroke-width="1.6" />
    </footer>
  </article>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { BookOpen } from 'lucide-vue-next';
import type { SummaryCardData } from '@/types/models';

const props = withDefaults(
  defineProps<{
    date: string;
    reference: string;
    card: SummaryCardData;
    clickable?: boolean;
  }>(),
  { clickable: true }
);

defineEmits<{ (e: 'select'): void }>();

const formattedDate = computed(() => {
  const parsed = new Date(`${props.date}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) return props.date;
  return parsed.toLocaleDateString(undefined, {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
});
</script>

<style scoped>
.summary-index-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 16px;
  padding: 20px;
  transition: border-color 0.15s ease;
}

.summary-index-card.interactive {
  cursor: pointer;
}

.summary-index-card.interactive:hover {
  border-color: var(--accent-primary);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.card-title {
  margin: 0 0 16px;
  font-size: 1.25rem;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.35;
}

.card-section {
  margin-bottom: 12px;
}

.card-body {
  margin: 4px 0 0;
  font-size: 0.94rem;
  line-height: 1.65;
  color: var(--text-primary);
}

.hairline-divider.compact {
  margin: 14px 0;
}

.card-prayer {
  margin: 0;
  font-style: italic;
  font-size: 1rem;
  line-height: 1.65;
  color: var(--text-muted);
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid var(--border-hairline);
  color: var(--text-muted);
}
</style>
