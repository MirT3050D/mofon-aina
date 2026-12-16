<template>
  <ion-page>
    <FocusLockOverlay />
    <ion-tabs>
      <ion-router-outlet />
      <ion-tab-bar
        v-if="!auth.isFocusLocked"
        slot="bottom"
        class="mofon-tab-bar"
      >
        <ion-tab-button tab="today" href="/today" class="mofon-tab-button">
          <BookOpen :size="20" :stroke-width="1.6" />
          <span class="tab-label">{{ t.tabs.today }}</span>
        </ion-tab-button>

        <ion-tab-button tab="pastor" href="/pastor" class="mofon-tab-button">
          <MessageSquareText :size="20" :stroke-width="1.6" />
          <span class="tab-label">{{ t.tabs.pastor }}</span>
        </ion-tab-button>

        <ion-tab-button tab="journal" href="/journal" class="mofon-tab-button">
          <Bookmark :size="20" :stroke-width="1.6" />
          <span class="tab-label">{{ t.tabs.journal }}</span>
        </ion-tab-button>

        <ion-tab-button tab="game" href="/game" class="mofon-tab-button">
          <Puzzle :size="20" :stroke-width="1.6" />
          <span class="tab-label">{{ t.tabs.game }}</span>
        </ion-tab-button>
      </ion-tab-bar>
    </ion-tabs>
  </ion-page>
</template>

<script setup lang="ts">
import {
  IonPage,
  IonRouterOutlet,
  IonTabBar,
  IonTabButton,
  IonTabs,
} from '@ionic/vue';
import { BookOpen, Bookmark, MessageSquareText, Puzzle } from 'lucide-vue-next';
import FocusLockOverlay from '@/components/FocusLockOverlay.vue';
import { useI18n } from '@/i18n/useI18n';
import { useAuthStore } from '@/stores/useAuthStore';

const auth = useAuthStore();
const { t } = useI18n();
</script>
