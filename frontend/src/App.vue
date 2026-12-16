<template>
  <ion-app>
    <ion-router-outlet />
  </ion-app>
</template>

<script setup lang="ts">
import { onMounted } from 'vue';
import { IonApp, IonRouterOutlet } from '@ionic/vue';
import { usePastorStore } from '@/stores/usePastorStore';

const pastorStore = usePastorStore();

onMounted(() => {
  void pastorStore.bindConnectivityWatcher();
});
</script>
