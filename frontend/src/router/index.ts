import { createRouter, createWebHistory } from '@ionic/vue-router';
import type { RouteRecordRaw } from 'vue-router';
import TabsLayout from '@/views/TabsLayout.vue';
import OnboardingPage from '@/views/OnboardingPage.vue';
import TodayPage from '@/views/TodayPage.vue';
import PastorChatPage from '@/views/PastorChatPage.vue';
import JournalPage from '@/views/JournalPage.vue';
import GamePage from '@/views/GamePage.vue';
import { useAuthStore } from '@/stores/useAuthStore';

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/today',
  },
  {
    path: '/onboarding',
    name: 'Onboarding',
    component: OnboardingPage,
  },
  {
    path: '/',
    component: TabsLayout,
    children: [
      {
        path: 'today',
        name: 'Today',
        component: TodayPage,
        meta: { requiresAuth: true },
      },
      {
        path: 'pastor',
        name: 'Pastor',
        component: PastorChatPage,
        meta: { requiresAuth: true },
      },
      {
        path: 'journal',
        name: 'Journal',
        component: JournalPage,
        meta: { requiresAuth: true },
      },
      {
        path: 'game',
        name: 'Game',
        component: GamePage,
        meta: { requiresAuth: true },
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  if (!auth.initialized) {
    await auth.bootstrap();
  }
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'Onboarding' };
  }
  if (to.name === 'Onboarding' && auth.isAuthenticated) {
    return { name: 'Today' };
  }
  // Enforce Focus Lock navigation guardrail on Journal & Game until reading + 1 reflection done
  if (
    auth.isFocusLocked &&
    (to.name === 'Journal' || to.name === 'Game')
  ) {
    return auth.readingCompletedToday ? { name: 'Pastor' } : { name: 'Today' };
  }
  return true;
});

export default router;
