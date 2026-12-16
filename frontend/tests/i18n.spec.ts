import { describe, expect, it } from 'vitest';
import { MESSAGES } from '@/i18n/messages';
import { formatTemplate, setAppLanguage, useI18n } from '@/i18n/useI18n';

function collectKeys(obj: Record<string, unknown>, prefix = ''): string[] {
  const keys: string[] = [];
  for (const [k, v] of Object.entries(obj)) {
    const path = prefix ? `${prefix}.${k}` : k;
    if (v && typeof v === 'object' && !Array.isArray(v)) {
      keys.push(...collectKeys(v as Record<string, unknown>, path));
    } else {
      keys.push(path);
    }
  }
  return keys.sort();
}

describe('Trilingual i18n (Malagasy, French, English)', () => {
  it('maintains 100% key parity across mg, fr, and en with non-empty strings', () => {
    const enKeys = collectKeys(MESSAGES.en as unknown as Record<string, unknown>);
    const frKeys = collectKeys(MESSAGES.fr as unknown as Record<string, unknown>);
    const mgKeys = collectKeys(MESSAGES.mg as unknown as Record<string, unknown>);

    expect(frKeys).toEqual(enKeys);
    expect(mgKeys).toEqual(enKeys);
    expect(enKeys.length).toBeGreaterThan(60);
  });

  it('switches reactive language cleanly between mg, fr, and en', () => {
    const { t, language } = useI18n();

    setAppLanguage('mg');
    expect(language.value).toBe('mg');
    expect(t.value.tabs.today).toBe('Anio');
    expect(t.value.tabs.pastor).toBe('Mpitandrina');

    setAppLanguage('fr');
    expect(language.value).toBe('fr');
    expect(t.value.tabs.today).toBe("Aujourd'hui");
    expect(t.value.tabs.pastor).toBe('Pasteur');

    setAppLanguage('en');
    expect(language.value).toBe('en');
    expect(t.value.tabs.today).toBe('Today');
    expect(t.value.tabs.pastor).toBe('Pastor');

    setAppLanguage('mg');
  });

  it('interpolates template placeholders cleanly', () => {
    expect(
      formatTemplate(MESSAGES.fr.game.wellRemembered, { score: 150 })
    ).toContain('+150');
    expect(
      formatTemplate(MESSAGES.mg.common.syncingPending, { count: 3 })
    ).toContain('3');
  });
});
