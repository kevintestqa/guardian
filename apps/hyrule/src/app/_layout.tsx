import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';
import { AppState, StyleSheet, View } from 'react-native';

import { colors } from '@/components/ui';
import { t } from '@/i18n';
import { WalletProvider } from '@/state/wallet';

/** True while the app is active; false when the app switcher is open ('inactive') or it's in the background. */
function useAppActive() {
  const [active, setActive] = useState(AppState.currentState === 'active');
  useEffect(() => {
    const sub = AppState.addEventListener('change', (state) => setActive(state === 'active'));
    return () => sub.remove();
  }, []);
  return active;
}

export default function RootLayout() {
  const active = useAppActive();
  return (
    <WalletProvider>
      <StatusBar style="dark" />
      <Stack screenOptions={{ headerTintColor: colors.primary, contentStyle: { backgroundColor: colors.bg } }}>
        <Stack.Screen name="index" options={{ headerShown: false }} />
        <Stack.Screen name="balance" options={{ title: t('portfolio.title'), headerBackVisible: false }} />
        <Stack.Screen name="buy" options={{ title: t('portfolio.buy') }} />
        <Stack.Screen name="review" options={{ title: t('review.title') }} />
      </Stack>
      {/* Plain white whenever the app isn't active, so the app-switcher snapshot shows no balance (B-20) */}
      {!active && <View style={[StyleSheet.absoluteFill, { backgroundColor: '#FFFFFF' }]} />}
    </WalletProvider>
  );
}
