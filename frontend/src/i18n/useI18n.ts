import { computed, ref } from 'vue';
import {
  LANGUAGE_OPTIONS,
  LOCALE_MAP,
  MESSAGES,
  type TranslationDictionary,
} from '@/i18n/messages';
import type { PreferredLanguage } from '@/types/models';

const activeLanguage = ref<PreferredLanguage>('mg');

export function setAppLanguage(lang: PreferredLanguage): void {
  activeLanguage.value = lang;
  if (typeof document !== 'undefined') {
    document.documentElement.lang = lang;
  }
}

export function formatTemplate(
  template: string,
  params: Record<string, string | number>
): string {
  return template.replace(/\{(\w+)\}/g, (_, key: string) =>
    params[key] !== undefined ? String(params[key]) : `{${key}}`
  );
}

export function formatLocalizedDate(
  isoDate: string,
  options: Intl.DateTimeFormatOptions
): string {
  const parsed = new Date(`${isoDate}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) return isoDate;
  const locale = LOCALE_MAP[activeLanguage.value] || 'en-US';
  try {
    return parsed.toLocaleDateString(locale, options);
  } catch {
    return parsed.toLocaleDateString('en-US', options);
  }
}

export function useI18n() {
  const t = computed<TranslationDictionary>(() => MESSAGES[activeLanguage.value]);
  const language = computed(() => activeLanguage.value);

  return {
    t,
    language,
    languages: LANGUAGE_OPTIONS,
    setLanguage: setAppLanguage,
    format: formatTemplate,
    formatDate: formatLocalizedDate,
  };
}
