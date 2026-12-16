import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import { Network } from '@capacitor/network';
import {
  cacheSessionWithMessages,
  db,
  getPendingOfflineMessages,
  queueOfflineMessage,
} from '@/db/dexie';
import { apiRequest } from '@/services/api';
import { useAuthStore } from '@/stores/useAuthStore';
import type {
  ChatMessage,
  DailyMana,
  MeditationSession,
  StreakUpdate,
  SummaryCardData,
} from '@/types/models';

export interface JournalListItem {
  id: string;
  mana: DailyMana;
  status: 'IN_PROGRESS' | 'COMPLETED';
  summary_card: SummaryCardData | null;
  started_at: string;
  completed_at: string | null;
  message_count: number;
}

export const usePastorStore = defineStore('pastor', () => {
  const activeSession = ref<MeditationSession | null>(null);
  const journalSessions = ref<JournalListItem[]>([]);
  const isOnline = ref(true);
  const sending = ref(false);
  const finishing = ref(false);
  const syncing = ref(false);
  const pendingCount = ref(0);
  const statusNotice = ref('');

  let networkListenerBound = false;

  const hasUserReplied = computed(() =>
    Boolean(activeSession.value?.messages.some((m) => m.role === 'user'))
  );

  async function refreshPendingCount(): Promise<void> {
    const pending = await getPendingOfflineMessages();
    pendingCount.value = pending.length;
  }

  async function bindConnectivityWatcher(): Promise<void> {
    if (networkListenerBound) return;
    networkListenerBound = true;

    try {
      const current = await Network.getStatus();
      isOnline.value = current.connected;
      await Network.addListener('networkStatusChange', async (status) => {
        isOnline.value = status.connected;
        if (status.connected) {
          await syncPendingSessions();
        }
      });
    } catch {
      if (typeof window !== 'undefined') {
        isOnline.value = navigator.onLine;
        window.addEventListener('online', () => {
          isOnline.value = true;
          void syncPendingSessions();
        });
        window.addEventListener('offline', () => {
          isOnline.value = false;
        });
      }
    }
  }

  async function openTodaySession(mana?: DailyMana): Promise<void> {
    statusNotice.value = '';
    // Instant local check first
    if (mana) {
      const localSess = await db.sessions.where('manaId').equals(mana.id).first();
      if (localSess) {
        const localMsgs = await db.messages
          .where('sessionId')
          .equals(localSess.id)
          .sortBy('createdAt');
        activeSession.value = {
          id: localSess.id,
          mana,
          status: localSess.status,
          summary_card: localSess.summaryCard,
          started_at: localSess.startedAt,
          completed_at: localSess.completedAt,
          messages: localMsgs.map((m) => ({
            id: m.id,
            session: m.sessionId,
            role: m.role,
            content: m.content,
            created_at: m.createdAt,
            synced: m.synced === 1,
          })),
        };
      }
    }

    if (!isOnline.value) {
      if (!activeSession.value && mana) {
        const offlineSessionId = `offline-${mana.id}`;
        activeSession.value = {
          id: offlineSessionId,
          mana,
          status: 'IN_PROGRESS',
          summary_card: null,
          started_at: new Date().toISOString(),
          completed_at: null,
          messages: [
            {
              id: `local-welcome-${mana.id}`,
              session: offlineSessionId,
              role: 'model',
              content:
                `Reflect quietly on ${mana.reference}. You are offline right now — write your thoughts below and your Pastor will reply as soon as you reconnect.`,
              created_at: new Date().toISOString(),
              synced: true,
            },
          ],
        };
      }
      return;
    }

    try {
      const session = await apiRequest<MeditationSession>('/sessions/today/', {
        method: 'POST',
        body: mana ? { mana_id: mana.id } : {},
      });
      activeSession.value = {
        ...session,
        messages: session.messages.map((m) => ({ ...m, synced: true })),
      };
      await cacheSessionWithMessages(
        {
          id: session.id,
          manaId: session.mana.id,
          manaDate: session.mana.date,
          reference: session.mana.reference,
          status: session.status,
          summaryCard: session.summary_card,
          startedAt: session.started_at,
          completedAt: session.completed_at,
        },
        session.messages
      );
      await syncPendingSessions();
    } catch {
      statusNotice.value =
        'Offline — Pastor will reply and sync your card as soon as you reconnect.';
    }
  }

  async function sendMessage(content: string): Promise<void> {
    const trimmed = content.trim();
    if (!trimmed || !activeSession.value) return;

    const auth = useAuthStore();
    sending.value = true;
    statusNotice.value = '';

    if (!isOnline.value) {
      const queued = await queueOfflineMessage(activeSession.value.id, trimmed);
      activeSession.value.messages.push({
        id: queued.id,
        session: queued.sessionId,
        role: 'user',
        content: queued.content,
        created_at: queued.createdAt,
        synced: false,
      });
      auth.markReflectionTurnCompleted();
      await refreshPendingCount();
      statusNotice.value =
        'Offline — Pastor will reply and sync your card as soon as you reconnect.';
      sending.value = false;
      return;
    }

    try {
      const result = await apiRequest<{
        user_message: ChatMessage;
        pastor_message: ChatMessage;
      }>(`/sessions/${activeSession.value.id}/messages/`, {
        method: 'POST',
        body: { content: trimmed },
      });
      activeSession.value.messages.push(
        { ...result.user_message, synced: true },
        { ...result.pastor_message, synced: true }
      );
      auth.markReflectionTurnCompleted();
      await cacheSessionWithMessages(
        {
          id: activeSession.value.id,
          manaId: activeSession.value.mana.id,
          manaDate: activeSession.value.mana.date,
          reference: activeSession.value.mana.reference,
          status: activeSession.value.status,
          summaryCard: activeSession.value.summary_card,
          startedAt: activeSession.value.started_at,
          completedAt: activeSession.value.completed_at,
        },
        activeSession.value.messages
      );
    } catch {
      // Queue locally if request fails due to dropped network
      const queued = await queueOfflineMessage(activeSession.value.id, trimmed);
      activeSession.value.messages.push({
        id: queued.id,
        session: queued.sessionId,
        role: 'user',
        content: queued.content,
        created_at: queued.createdAt,
        synced: false,
      });
      auth.markReflectionTurnCompleted();
      await refreshPendingCount();
      statusNotice.value =
        'Offline — Pastor will reply and sync your card as soon as you reconnect.';
    } finally {
      sending.value = false;
    }
  }

  async function finishAndSaveCard(): Promise<SummaryCardData | null> {
    if (!activeSession.value) return null;
    const auth = useAuthStore();
    finishing.value = true;
    statusNotice.value = '';

    try {
      const result = await apiRequest<{
        session: MeditationSession;
        streak: StreakUpdate;
      }>(`/sessions/${activeSession.value.id}/finish/`, {
        method: 'POST',
        body: {},
      });
      activeSession.value = {
        ...result.session,
        messages: result.session.messages.map((m) => ({ ...m, synced: true })),
      };
      auth.applyStreakUpdate(
        result.streak.streak_count,
        result.streak.grace_days_available
      );
      auth.markReadingCompleted();
      auth.markReflectionTurnCompleted();
      await cacheSessionWithMessages(
        {
          id: result.session.id,
          manaId: result.session.mana.id,
          manaDate: result.session.mana.date,
          reference: result.session.mana.reference,
          status: result.session.status,
          summaryCard: result.session.summary_card,
          startedAt: result.session.started_at,
          completedAt: result.session.completed_at,
        },
        result.session.messages
      );
      await loadJournal();
      return result.session.summary_card;
    } catch {
      await db.sessions.update(activeSession.value.id, { pendingFinish: true });
      statusNotice.value =
        'Offline — Your Summary Card will be generated and saved once reconnected.';
      return null;
    } finally {
      finishing.value = false;
    }
  }

  async function syncPendingSessions(): Promise<void> {
    if (syncing.value || !isOnline.value) return;
    const pending = await getPendingOfflineMessages();
    if (!pending.length) {
      pendingCount.value = 0;
      return;
    }

    syncing.value = true;
    const auth = useAuthStore();
    try {
      const grouped = new Map<string, typeof pending>();
      for (const msg of pending) {
        const bucket = grouped.get(msg.sessionId) ?? [];
        bucket.push(msg);
        grouped.set(msg.sessionId, bucket);
      }

      for (const [sessionId, msgs] of grouped.entries()) {
        if (sessionId.startsWith('offline-')) continue;
        const localSess = await db.sessions.get(sessionId);
        const result = await apiRequest<{
          session: MeditationSession;
          streak: StreakUpdate | null;
        }>(`/sessions/${sessionId}/sync/`, {
          method: 'POST',
          body: {
            messages: msgs.map((m) => ({
              content: m.content,
              client_created_at: m.createdAt,
            })),
            finish_session: Boolean(localSess?.pendingFinish),
          },
        });

        await db.messages.bulkDelete(msgs.map((m) => m.id));
        await cacheSessionWithMessages(
          {
            id: result.session.id,
            manaId: result.session.mana.id,
            manaDate: result.session.mana.date,
            reference: result.session.mana.reference,
            status: result.session.status,
            summaryCard: result.session.summary_card,
            startedAt: result.session.started_at,
            completedAt: result.session.completed_at,
            pendingFinish: false,
          },
          result.session.messages
        );

        if (activeSession.value?.id === sessionId) {
          activeSession.value = {
            ...result.session,
            messages: result.session.messages.map((m) => ({ ...m, synced: true })),
          };
        }
        if (result.streak) {
          auth.applyStreakUpdate(
            result.streak.streak_count,
            result.streak.grace_days_available
          );
        }
      }
      statusNotice.value = '';
    } finally {
      syncing.value = false;
      await refreshPendingCount();
    }
  }

  async function loadJournal(): Promise<void> {
    // Load local Dexie sessions first
    const localSessions = await db.sessions.orderBy('manaDate').reverse().toArray();
    if (localSessions.length && !journalSessions.value.length) {
      const hydrated: JournalListItem[] = [];
      for (const s of localSessions) {
        const mana = await db.dailyMana.get(s.manaId);
        if (!mana) continue;
        const msgCount = await db.messages.where('sessionId').equals(s.id).count();
        hydrated.push({
          id: s.id,
          mana,
          status: s.status,
          summary_card: s.summaryCard,
          started_at: s.startedAt,
          completed_at: s.completedAt,
          message_count: msgCount,
        });
      }
      journalSessions.value = hydrated;
    }

    if (!isOnline.value) return;
    try {
      const remote = await apiRequest<JournalListItem[]>('/sessions/');
      journalSessions.value = remote;
    } catch {
      // Keep cached Dexie journal
    }
  }

  async function fetchSessionDetail(sessionId: string): Promise<MeditationSession | null> {
    try {
      const detail = await apiRequest<MeditationSession>(`/sessions/${sessionId}/`);
      await cacheSessionWithMessages(
        {
          id: detail.id,
          manaId: detail.mana.id,
          manaDate: detail.mana.date,
          reference: detail.mana.reference,
          status: detail.status,
          summaryCard: detail.summary_card,
          startedAt: detail.started_at,
          completedAt: detail.completed_at,
        },
        detail.messages
      );
      return detail;
    } catch {
      const localSess = await db.sessions.get(sessionId);
      if (!localSess) return null;
      const mana = await db.dailyMana.get(localSess.manaId);
      if (!mana) return null;
      const msgs = await db.messages.where('sessionId').equals(sessionId).sortBy('createdAt');
      return {
        id: localSess.id,
        mana,
        status: localSess.status,
        summary_card: localSess.summaryCard,
        started_at: localSess.startedAt,
        completed_at: localSess.completedAt,
        messages: msgs.map((m) => ({
          id: m.id,
          session: m.sessionId,
          role: m.role,
          content: m.content,
          created_at: m.createdAt,
          synced: m.synced === 1,
        })),
      };
    }
  }

  return {
    activeSession,
    journalSessions,
    isOnline,
    sending,
    finishing,
    syncing,
    pendingCount,
    statusNotice,
    hasUserReplied,
    bindConnectivityWatcher,
    openTodaySession,
    sendMessage,
    finishAndSaveCard,
    syncPendingSessions,
    loadJournal,
    fetchSessionDetail,
  };
});
