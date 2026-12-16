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
          <span class="tab-label">Today</span>
        </ion-tab-button>

        <ion-tab-button tab="pastor" href="/pastor" class="mofon-tab-button">
          <MessageSquareText :size="20" :stroke-width="1.6" />
          <span class="tab-label">Pastor</span>
        </ion-tab-button>

        <ion-tab-button tab="journal" href="/journal" class="mofon-tab-button">
          <Bookmark :size="20" :stroke-width="1.6" />
          <span class="tab-label">Journal</span>
        </ion-tab-button>

        <ion-tab-button tab="game" href="/game" class="mofon-tab-button">
          <Puzzle :size="20" :stroke-width="1.6" />
          <span class="tab-label">Game</span>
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
import { useAuthStore } from '@/stores/useAuthStore';

const auth = useAuthStore();
</script>
