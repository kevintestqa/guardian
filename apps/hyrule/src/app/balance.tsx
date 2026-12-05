// Portfolio screen.
import { useRouter } from 'expo-router';
import { Text, View } from 'react-native';

import { Button, Card, colors, moneyFits, Screen, styles, useAccessibilityTextSize } from '@/components/ui';
import { fixtures, ids } from '@/lib/contract';
import { formatQty, formatUSD, holdingValueCents } from '@/lib/money';
import { useWallet } from '@/state/wallet';

export default function Balance() {
  const router = useRouter();
  const wallet = useWallet();
  // At accessibility text sizes there's no room for one line: stack instead of hiding the name (B-14).
  const stacked = useAccessibilityTextSize();

  const signOut = () => {
    wallet.signOut();
    router.replace('/');
  };

  return (
    <Screen>
      <Card>
        <Text style={styles.label}>Total balance</Text>
        <Text testID={ids.portfolioTotalText} style={styles.big} {...moneyFits}>
          {formatUSD(wallet.totalCents)}
        </Text>
        <Text testID={ids.portfolioCashText} style={styles.muted}>
          Cash {formatUSD(wallet.cashCents)}
        </Text>
      </Card>

      <Text style={styles.label}>Assets</Text>
      {fixtures.assets.map((asset) => {
        const micros = wallet.holdings[asset.symbol];
        return (
          <Card key={asset.symbol} testID={ids.assetRowPrefix + asset.symbol} style={stacked ? styles.stack : styles.row}>
            <View style={stacked ? { gap: 2 } : { flex: 1, gap: 2 }}>
              <Text style={[styles.body, { fontWeight: '600' }]}>{asset.name}</Text>
              <Text testID={ids.assetQtyPrefix + asset.symbol} style={styles.muted}>
                {formatQty(micros)} {asset.symbol}
              </Text>
            </View>
            <Text testID={ids.assetValuePrefix + asset.symbol} style={[styles.body, { color: colors.text }]} {...moneyFits}>
              {formatUSD(holdingValueCents(micros, asset.priceCents))}
            </Text>
            <Button
              compact
              testID={ids.assetBuyButtonPrefix + asset.symbol}
              title="Buy"
              accessibilityLabel={`Buy ${asset.name}`}
              onPress={() => router.push({ pathname: '/buy', params: { symbol: asset.symbol } })}
            />
          </Card>
        );
      })}

      <Button testID={ids.signOutButton} title="Sign out" variant="secondary" onPress={signOut} />
    </Screen>
  );
}
