/**
 * 3-Tier Missing-Word Verse Recall Game engine
 * Supports Malagasy, French, and English with accent-tolerant fuzzy matching.
 */

export type GameLevel = 1 | 2 | 3;

export interface VerseToken {
  index: number;
  raw: string;
  clean: string;
  leadingPunct: string;
  trailingPunct: string;
  isBlank: boolean;
}

export interface VersePuzzle {
  reference: string;
  level: GameLevel;
  tokens: VerseToken[];
  blankIndices: number[];
  answerWords: string[];
  choices: string[]; // Level 1 (4 options) or Level 2 (scrambled tiles)
}

const DISTRACTOR_POOL = [
  'fiadanana',
  'fahasoavana',
  'fitiavana',
  'fahamarinana',
  'finoana',
  'fanantenana',
  'fahendrena',
  'herin',
  'fahazavana',
  'lalan',
  'fo',
  'fanahy',
  'vavaka',
  'fisaorana',
  'grace',
  'peace',
  'shepherd',
  'truth',
  'trust',
  'paix',
  'lumière',
  'chemin',
];

/**
 * Normalize text for accent-tolerant, punctuation-insensitive comparison
 * across Malagasy, French, and English.
 */
export function normalizeForRecall(input: string): string {
  return input
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[’'`]/g, "'")
    .replace(/[^a-z0-9'\s-]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * Levenshtein distance for minor spelling / accent tolerance in Level 3 Recall.
 */
export function levenshteinDistance(a: string, b: string): number {
  const m = a.length;
  const n = b.length;
  if (m === 0) return n;
  if (n === 0) return m;

  const prev = new Array<number>(n + 1);
  const curr = new Array<number>(n + 1);
  for (let j = 0; j <= n; j += 1) prev[j] = j;

  for (let i = 1; i <= m; i += 1) {
    curr[0] = i;
    for (let j = 1; j <= n; j += 1) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      curr[j] = Math.min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost);
    }
    for (let j = 0; j <= n; j += 1) prev[j] = curr[j];
  }
  return prev[n];
}

/**
 * Fuzzy accent-tolerant matcher for Level 3 direct text recall.
 * Allows minor Malagasy/French accent differences and 1-char typo on words >= 5 chars.
 */
export function isRecallMatch(expected: string, actual: string): boolean {
  const normExpected = normalizeForRecall(expected);
  const normActual = normalizeForRecall(actual);
  if (!normExpected || !normActual) return false;
  if (normExpected === normActual) return true;

  const maxEdits = normExpected.length >= 6 ? 2 : normExpected.length >= 4 ? 1 : 0;
  return levenshteinDistance(normExpected, normActual) <= maxEdits;
}

function splitWordPunctuation(raw: string): {
  leading: string;
  core: string;
  trailing: string;
} {
  const match = raw.match(/^([^a-zA-Z0-9À-ÿ'’]*)(.*?)([^a-zA-Z0-9À-ÿ'’]*)$/);
  if (!match) return { leading: '', core: raw, trailing: '' };
  return { leading: match[1] || '', core: match[2] || raw, trailing: match[3] || '' };
}

function deterministicShuffle<T>(items: T[], seedText: string): T[] {
  const copy = [...items];
  let seed = 0;
  for (let i = 0; i < seedText.length; i += 1) {
    seed = (seed * 31 + seedText.charCodeAt(i)) >>> 0;
  }
  for (let i = copy.length - 1; i > 0; i -= 1) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const j = seed % (i + 1);
    const tmp = copy[i];
    copy[i] = copy[j];
    copy[j] = tmp;
  }
  return copy;
}

export function buildVersePuzzle(
  reference: string,
  verseText: string,
  level: GameLevel
): VersePuzzle {
  const rawWords = verseText.trim().split(/\s+/).filter(Boolean);
  const tokens: VerseToken[] = rawWords.map((raw, index) => {
    const { leading, core, trailing } = splitWordPunctuation(raw);
    return {
      index,
      raw,
      clean: core,
      leadingPunct: leading,
      trailingPunct: trailing,
      isBlank: false,
    };
  });

  // Candidate words: meaningful words (>= 4 chars)
  const candidates = tokens
    .filter((t) => normalizeForRecall(t.clean).length >= 4)
    .map((t) => t.index);

  const blankTargetCount =
    level === 1 ? 1 : level === 2 ? Math.min(4, Math.max(2, Math.floor(candidates.length / 4))) : Math.min(3, Math.max(2, Math.floor(candidates.length / 5)));

  const shuffledCandidates = deterministicShuffle(
    candidates.length ? candidates : tokens.map((t) => t.index),
    `${reference}:${level}`
  );
  const blankIndices = shuffledCandidates
    .slice(0, Math.min(blankTargetCount, tokens.length))
    .sort((a, b) => a - b);

  const blankSet = new Set(blankIndices);
  for (const token of tokens) {
    token.isBlank = blankSet.has(token.index);
  }

  const answerWords = blankIndices.map((idx) => tokens[idx].clean);
  let choices: string[] = [];

  if (level === 1) {
    const answer = answerWords[0] || '';
    const answerNorm = normalizeForRecall(answer);
    const otherVerseWords = tokens
      .filter((t) => !t.isBlank && normalizeForRecall(t.clean).length >= 4)
      .map((t) => t.clean);

    const distractorCandidates = [...otherVerseWords, ...DISTRACTOR_POOL].filter(
      (w) => normalizeForRecall(w) !== answerNorm
    );
    const uniqueDistractors: string[] = [];
    const seen = new Set<string>([answerNorm]);
    for (const candidate of deterministicShuffle(distractorCandidates, `${reference}:d`)) {
      const norm = normalizeForRecall(candidate);
      if (!seen.has(norm)) {
        seen.add(norm);
        uniqueDistractors.push(candidate);
      }
      if (uniqueDistractors.length === 3) break;
    }
    choices = deterministicShuffle([answer, ...uniqueDistractors], `${reference}:c`);
  } else if (level === 2) {
    choices = deterministicShuffle([...answerWords], `${reference}:tiles`);
  }

  return {
    reference,
    level,
    tokens,
    blankIndices,
    answerWords,
    choices,
  };
}

export function scoreLevel(level: GameLevel, attempts: number): number {
  const base = level === 1 ? 50 : level === 2 ? 100 : 150;
  const penalty = Math.max(0, attempts - 1) * 15;
  return Math.max(20, base - penalty);
}
