import { defineStore } from 'pinia';
import { ref } from 'vue';
import { Network } from '@capacitor/network';
import {
  cacheDailyManaList,
  db,
  getCachedTodayMana,
} from '@/db/dexie';
import { apiRequest } from '@/services/api';
import type { DailyMana } from '@/types/models';

export const useManaStore = defineStore('mana', () => {
  const todayMana = ref<DailyMana | null>(null);
  const recentMana = ref<DailyMana[]>([]);
  const isOnline = ref(true);
  const loading = ref(false);
  const errorMessage = ref('');

  async function checkConnectivity(): Promise<boolean> {
    try {
      const status = await Network.getStatus();
      isOnline.value = status.connected;
      return status.connected;
    } catch {
      const online = typeof navigator !== 'undefined' ? navigator.onLine : true;
      isOnline.value = online;
      return online;
    }
  }

  /**
   * Dexie-first read flow (<50ms instant local load), followed by background sync when online.
   */
  async function loadTodayMana(): Promise<void> {
    loading.value = true;
    errorMessage.value = '';

    // 1. Instant local read from IndexedDB (Dexie)
    const cached = await getCachedTodayMana();
    if (cached) {
      todayMana.value = cached;
    }
    const cachedRecent = await db.dailyMana.orderBy('date').reverse().limit(30).toArray();
    if (cachedRecent.length) {
      recentMana.value = cachedRecent;
    }

    // 2. Background network sync if connected
    const connected = await checkConnectivity();
    if (!connected) {
      loading.value = false;
      return;
    }

    try {
      const [latestToday, recent] = await Promise.all([
        apiRequest<DailyMana>('/mana/today/'),
        apiRequest<DailyMana[]>('/mana/recent/'),
      ]);
      todayMana.value = latestToday;
      recentMana.value = recent;
      await cacheDailyManaList(recent.length ? recent : [latestToday]);
    } catch (err) {
      if (!todayMana.value) {
        errorMessage.value =
          err instanceof Error ? err.message : "Could not load today's Mana.";
      }
    } finally {
      loading.value = false;
    }
  }

  return {
    todayMana,
    recentMana,
    isOnline,
    loading,
    errorMessage,
    checkConnectivity,
    loadTodayMana,
  };
});
