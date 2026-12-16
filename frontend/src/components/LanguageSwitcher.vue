<template>
  <div class="lang-switcher" role="group" aria-label="Language selector">
    <button
      v-for="item in languages"
      :key="item.code"
      type="button"
      class="lang-btn"
      :class="{ active: language === item.code }"
      :title="item.label"
      @click="handleSelect(item.code)"
    >
      {{ item.short }}
    </button>
  </div>
</template>

<script setup lang="ts">
import { useI18n } from '@/i18n/useI18n';
import type { PreferredLanguage } from '@/types/models';

const emit = defineEmits<{ (e: 'change', lang: PreferredLanguage): void }>();
const { language, languages, setLanguage } = useI18n();

function handleSelect(code: PreferredLanguage) {
  setLanguage(code);
  emit('change', code);
}
</script>

<style scoped>
.lang-switcher {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 2px;
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 9px;
}

.lang-btn {
  border: 0;
  background: transparent;
  color: var(--text-muted);
  padding: 5px 8px;
  border-radius: 7px;
  font-family: var(--font-sans);
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  cursor: pointer;
}

.lang-btn.active {
  background: var(--bg-elevated);
  color: var(--accent-primary);
  border: 1px solid var(--border-hairline);
}
</style>
