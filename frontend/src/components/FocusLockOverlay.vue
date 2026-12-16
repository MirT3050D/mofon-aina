<template>
  <aside
    v-if="auth.isFocusLocked"
    class="focus-lock-banner"
    role="status"
    aria-live="polite"
  >
    <div class="focus-lock-inner">
      <div class="focus-title-row">
        <Lock :size="16" :stroke-width="1.75" class="lock-icon" />
        <span class="micro-label focus-heading">{{ t.focusLock.heading }}</span>
      </div>
      <p class="focus-copy">
        {{ t.focusLock.copy }}
      </p>
      <div class="focus-steps">
        <span class="focus-step" :class="{ done: auth.readingCompletedToday }">
          <CheckCircle2 v-if="auth.readingCompletedToday" :size="14" :stroke-width="1.75" />
          <Circle v-else :size="14" :stroke-width="1.75" />
          {{ t.focusLock.stepReading }}
        </span>
        <span class="focus-step" :class="{ done: auth.reflectionTurnCompletedToday }">
          <CheckCircle2 v-if="auth.reflectionTurnCompletedToday" :size="14" :stroke-width="1.75" />
          <Circle v-else :size="14" :stroke-width="1.75" />
          {{ t.focusLock.stepReflection }}
        </span>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { CheckCircle2, Circle, Lock } from 'lucide-vue-next';
import { useI18n } from '@/i18n/useI18n';
import { useAuthStore } from '@/stores/useAuthStore';

const auth = useAuthStore();
const { t } = useI18n();
</script>

<style scoped>
.focus-lock-banner {
  background: var(--bg-surface);
  border-bottom: 1px solid var(--border-hairline);
  padding: 12px 18px;
}

.focus-lock-inner {
  max-width: 680px;
  margin: 0 auto;
}

.focus-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.lock-icon {
  color: var(--accent-primary);
}

.focus-heading {
  color: var(--accent-primary);
}

.focus-copy {
  margin: 0 0 8px;
  font-size: 0.86rem;
  line-height: 1.5;
  color: var(--text-primary);
}

.focus-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
}

.focus-step {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--text-muted);
}

.focus-step.done {
  color: var(--accent-sage);
}
</style>
