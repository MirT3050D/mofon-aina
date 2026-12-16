import Dexie, { type Table } from 'dexie';
import type { ChatMessage, DailyMana, SummaryCardData } from '@/types/models';

export interface LocalManaRecord extends DailyMana {}

export interface LocalSessionRecord {
  id: string;
  manaId: string;
  manaDate: string;
  reference: string;
  status: 'IN_PROGRESS' | 'COMPLETED';
  summaryCard: SummaryCardData | null;
  startedAt: string;
  completedAt: string | null;
  pendingFinish?: boolean;
}

export interface LocalMessageRecord {
  id: string;
  sessionId: string;
  role: 'user' | 'model';
  content: string;
  createdAt: string;
  synced: number; // 0 = unsynced offline queue, 1 = synced with server
}

export interface LocalGameVerseRecord {
  id: string;
  date: string;
  reference: string;
  verse_text: string;
}

export class MofonAinaDB extends Dexie {
  dailyMana!: Table<LocalManaRecord, string>;
  sessions!: Table<LocalSessionRecord, string>;
  messages!: Table<LocalMessageRecord, string>;
  gameVerses!: Table<LocalGameVerseRecord, string>;

  constructor() {
    super('mofon_aina_offline_v1');
    this.version(1).stores({
      dailyMana: 'id, &date',
      sessions: 'id, manaId, manaDate, status',
      messages: 'id, sessionId, createdAt, synced',
      gameVerses: 'id, date',
    });
  }
}

export const db = new MofonAinaDB();

export async function cacheDailyManaList(items: DailyMana[]): Promise<void> {
  if (!items.length) return;
  await db.transaction('rw', db.dailyMana, db.gameVerses, async () => {
    for (const item of items) {
      const existingByDate = await db.dailyMana.where('date').equals(item.date).first();
      if (existingByDate && existingByDate.id !== item.id) {
        await db.dailyMana.delete(existingByDate.id);
      }
    }
    await db.dailyMana.bulkPut(items);
    await db.gameVerses.bulkPut(
      items.map((m) => ({
        id: m.id,
        date: m.date,
        reference: m.reference,
        verse_text: m.verse_text,
      }))
    );
    // Keep last 30 days in local cache
    const all = await db.dailyMana.orderBy('date').reverse().toArray();
    if (all.length > 30) {
      const staleIds = all.slice(30).map((item) => item.id);
      await db.dailyMana.bulkDelete(staleIds);
    }
  });
}

export async function getCachedTodayMana(): Promise<DailyMana | undefined> {
  const today = new Date().toISOString().slice(0, 10);
  const exact = await db.dailyMana.where('date').equals(today).first();
  if (exact) return exact;
  return db.dailyMana.orderBy('date').reverse().first();
}

export async function cacheSessionWithMessages(
  session: LocalSessionRecord,
  messages: ChatMessage[]
): Promise<void> {
  await db.transaction('rw', db.sessions, db.messages, async () => {
    await db.sessions.put(session);
    // Replace synced server messages while preserving any still-unsynced local items
    const existing = await db.messages.where('sessionId').equals(session.id).toArray();
    const syncedIds = existing.filter((m) => m.synced === 1).map((m) => m.id);
    if (syncedIds.length) {
      await db.messages.bulkDelete(syncedIds);
    }
    await db.messages.bulkPut(
      messages.map((m) => ({
        id: m.id,
        sessionId: session.id,
        role: m.role,
        content: m.content,
        createdAt: m.created_at,
        synced: m.synced === false ? 0 : 1,
      }))
    );
  });
}

export async function queueOfflineMessage(
  sessionId: string,
  content: string
): Promise<LocalMessageRecord> {
  const record: LocalMessageRecord = {
    id: `local-${crypto.randomUUID()}`,
    sessionId,
    role: 'user',
    content,
    createdAt: new Date().toISOString(),
    synced: 0,
  };
  await db.messages.put(record);
  return record;
}

export async function getPendingOfflineMessages(
  sessionId?: string
): Promise<LocalMessageRecord[]> {
  const unsynced = await db.messages.where('synced').equals(0).sortBy('createdAt');
  if (!sessionId) return unsynced;
  return unsynced.filter((m) => m.sessionId === sessionId);
}

export async function clearAllOfflineUserData(): Promise<void> {
  await db.transaction('rw', db.sessions, db.messages, async () => {
    await db.sessions.clear();
    await db.messages.clear();
  });
}
