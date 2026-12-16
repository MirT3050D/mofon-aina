import 'fake-indexeddb/auto';
import { beforeEach, describe, expect, it } from 'vitest';
import {
  cacheDailyManaList,
  clearAllOfflineUserData,
  db,
  getCachedTodayMana,
  getPendingOfflineMessages,
  queueOfflineMessage,
} from '@/db/dexie';

describe('Dexie offline-first storage', () => {
  beforeEach(async () => {
    await db.dailyMana.clear();
    await db.sessions.clear();
    await db.messages.clear();
    await db.gameVerses.clear();
  });

  it('caches daily mana and reads today mana immediately from IndexedDB', async () => {
    const today = new Date().toISOString().slice(0, 10);
    await cacheDailyManaList([
      {
        id: 'mana-1',
        date: today,
        reference: 'Salamo 23:1',
        verse_text: 'Jehovah no Mpiandry ahy.',
        mana_explanation: 'Mitantana antsika Andriamanitra.',
        source_url: 'https://www.mana-isanandro.fr/',
        created_at: new Date().toISOString(),
      },
    ]);

    const cached = await getCachedTodayMana();
    expect(cached?.reference).toBe('Salamo 23:1');
    expect(await db.gameVerses.count()).toBe(1);
  });

  it('queues offline messages with synced=0 and clears user data on logout', async () => {
    await queueOfflineMessage('session-1', 'Misaotra Tompo noho ny fiadananao.');
    await queueOfflineMessage('session-1', 'Hivavaka aho alohan ny hiasa.');

    const pending = await getPendingOfflineMessages('session-1');
    expect(pending).toHaveLength(2);
    expect(pending[0].synced).toBe(0);

    await clearAllOfflineUserData();
    expect(await getPendingOfflineMessages()).toHaveLength(0);
  });
});
