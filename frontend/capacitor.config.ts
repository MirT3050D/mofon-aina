import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'mg.mofonaina.app',
  appName: "Mofon'Aina",
  webDir: 'dist',
  server: {
    androidScheme: 'https',
    iosScheme: 'https',
  },
  plugins: {
    LocalNotifications: {
      smallIcon: 'ic_stat_mofon_aina',
      iconColor: '#B85D3B',
    },
  },
};

export default config;
