import { Capacitor } from '@capacitor/core';
import { LocalNotifications } from '@capacitor/local-notifications';
import type { ReminderLevel } from '@/types/models';

const DAILY_REMINDER_ID = 7001;

export interface ReminderScheduleResult {
  scheduled: boolean;
  platform: 'native' | 'web';
  message: string;
}

function parseTimeString(timeStr: string): { hour: number; minute: number } {
  const [h = '7', m = '0'] = timeStr.split(':');
  const hour = Math.min(23, Math.max(0, Number.parseInt(h, 10) || 7));
  const minute = Math.min(59, Math.max(0, Number.parseInt(m, 10) || 0));
  return { hour, minute };
}

export async function scheduleDisciplineReminder(
  reminderTime: string,
  level: ReminderLevel
): Promise<ReminderScheduleResult> {
  const { hour, minute } = parseTimeString(reminderTime);

  if (!Capacitor.isNativePlatform()) {
    return {
      scheduled: true,
      platform: 'web',
      message: `Daily reminder preference saved for ${String(hour).padStart(2, '0')}:${String(
        minute
      ).padStart(2, '0')} (Level ${level}). Native alarms activate automatically on Android/iOS builds.`,
    };
  }

  const perms = await LocalNotifications.requestPermissions();
  if (perms.display !== 'granted') {
    return {
      scheduled: false,
      platform: 'native',
      message: 'Notification permission was not granted.',
    };
  }

  await LocalNotifications.cancel({ notifications: [{ id: DAILY_REMINDER_ID }] });

  const copyByLevel: Record<ReminderLevel, { title: string; body: string }> = {
    1: {
      title: "Mofon'Aina — Mana Isan'andro",
      body: "Today's scripture is waiting for a quiet moment with God.",
    },
    2: {
      title: "Time for Today's Mana",
      body: "Keep your spiritual rhythm steady — open today's reading.",
    },
    3: {
      title: "Quiet Time Focus",
      body: "Open Mofon'Aina to complete today's scripture and reflection.",
    },
  };

  const copy = copyByLevel[level];

  await LocalNotifications.schedule({
    notifications: [
      {
        id: DAILY_REMINDER_ID,
        title: copy.title,
        body: copy.body,
        schedule: {
          on: { hour, minute },
          allowWhileIdle: level >= 2,
          repeats: true,
        },
        extra: {
          reminderLevel: level,
          triggerFocusLock: level === 3,
        },
      },
    ],
  });

  return {
    scheduled: true,
    platform: 'native',
    message: `Scheduled Level ${level} reminder at ${String(hour).padStart(2, '0')}:${String(
      minute
    ).padStart(2, '0')}.`,
  };
}

export async function bindNotificationListeners(
  onTriggerFocusLock: () => void
): Promise<void> {
  if (!Capacitor.isNativePlatform()) return;
  await LocalNotifications.addListener('localNotificationActionPerformed', (event) => {
    const extra = event.notification?.extra as { triggerFocusLock?: boolean } | undefined;
    if (extra?.triggerFocusLock) {
      onTriggerFocusLock();
    }
  });
}
