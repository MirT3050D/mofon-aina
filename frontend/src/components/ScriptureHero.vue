<template>
  <section class="scripture-hero reading-measure" aria-label="Daily scripture">
    <p class="scripture-reference">{{ reference }}</p>
    <blockquote class="scripture-verse serif-display">
      {{ verseText }}
    </blockquote>
  </section>
</template>

<script setup lang="ts">
defineProps<{
  reference: string;
  verseText: string;
}>();
</script>

<style scoped>
.scripture-hero {
  margin: 24px 0 28px;
}

.scripture-reference {
  font-family: var(--font-sans);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  font-variant-caps: all-small-caps;
  color: var(--accent-primary);
  margin: 0 0 12px;
}

.scripture-verse {
  margin: 0;
  padding: 4px 0 4px 18px;
  border-left: 2px solid var(--accent-primary);
  font-size: 1.35rem;
  line-height: 1.75;
  color: var(--text-primary);
  font-weight: 400;
}
</style>
