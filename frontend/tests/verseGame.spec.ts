import { describe, expect, it } from 'vitest';
import {
  buildVersePuzzle,
  isRecallMatch,
  normalizeForRecall,
  scoreLevel,
} from '@/services/verseGame';

const SAMPLE_VERSE =
  "Jehovah no Mpiandry ahy, tsy hanan-java-mahory aho. Mampandry ahy amin'ny ahi-maitso Izy.";

describe('verseGame service', () => {
  it('builds a Level 1 puzzle with 1 blank and 4 unique choices including the answer', () => {
    const puzzle = buildVersePuzzle('Salamo 23:1-2', SAMPLE_VERSE, 1);
    expect(puzzle.blankIndices).toHaveLength(1);
    expect(puzzle.choices).toHaveLength(4);
    expect(puzzle.choices).toContain(puzzle.answerWords[0]);
  });

  it('builds a Level 2 puzzle with scrambled tiles matching every blank word', () => {
    const puzzle = buildVersePuzzle('Salamo 23:1-2', SAMPLE_VERSE, 2);
    expect(puzzle.blankIndices.length).toBeGreaterThanOrEqual(2);
    expect([...puzzle.choices].sort()).toEqual([...puzzle.answerWords].sort());
  });

  it('matches Level 3 recall tolerating accents, case, punctuation, and minor typos', () => {
    expect(normalizeForRecall('Fiadànana!')).toBe('fiadanana');
    expect(isRecallMatch('lumière', 'Lumiere')).toBe(true);
    expect(isRecallMatch('Mpiandry', 'mpiandry')).toBe(true);
    expect(isRecallMatch('fahamarinana', 'fahamrinana')).toBe(true);
    expect(isRecallMatch('Mpiandry', 'fitiavana')).toBe(false);
  });

  it('scores higher levels generously and applies attempt penalties with a floor', () => {
    expect(scoreLevel(3, 1)).toBeGreaterThan(scoreLevel(2, 1));
    expect(scoreLevel(2, 1)).toBeGreaterThan(scoreLevel(1, 1));
    expect(scoreLevel(1, 10)).toBe(20);
  });
});
