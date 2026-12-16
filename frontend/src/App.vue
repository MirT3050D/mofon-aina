<template>
  <ion-app>
    <ion-router-outlet />
  </ion-app>
</template>

<script setup lang="ts">
import { onMounted } from 'vue';
import { IonApp, IonRouterOutlet } from '@ionic/vue';
import { bindNotificationListeners } from '@/services/notifications';
import { useAuthStore } from '@/stores/useAuthStore';
import { usePastorStore } from '@/stores/usePastorStore';

const authStore = useAuthStore();
const pastorStore = usePastorStore();

onMounted(() => {
  void pastorStore.bindConnectivityWatcher();
  void bindNotificationListeners(() => {
    authStore.triggerFocusLock();
  });
});
</script>
