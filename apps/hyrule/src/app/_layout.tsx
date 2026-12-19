import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

import { colors } from '@/components/ui';
import { t } from '@/i18n';
import { WalletProvider } from '@/state/wallet';

export default function RootLayout() {
  return (
    <WalletProvider>
      <StatusBar style="dark" />
      <Stack screenOptions={{ headerTintColor: colors.primary, contentStyle: { backgroundColor: colors.bg } }}>
        <Stack.Screen name="index" options={{ headerShown: false }} />
        <Stack.Screen name="balance" options={{ title: t('portfolio.title'), headerBackVisible: false }} />
        <Stack.Screen name="buy" options={{ title: t('portfolio.buy') }} />
        <Stack.Screen name="review" options={{ title: t('review.title') }} />
      </Stack>
    </WalletProvider>
  );
}
