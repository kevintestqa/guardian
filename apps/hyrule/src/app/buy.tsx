// Buy screen: enter a USD amount for one asset.
import { Stack, useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';
import { Text, TextInput } from 'react-native';

import { Button, Card, colors, ErrorText, inputFits, Screen, styles } from '@/components/ui';
import { t } from '@/i18n';
import { assetBySymbol, ids } from '@/lib/contract';
import { checkAmount, formatQty, formatUSD } from '@/lib/money';
import { useWallet } from '@/state/wallet';

export default function Buy() {
  const router = useRouter();
  const wallet = useWallet();
  const { symbol } = useLocalSearchParams<{ symbol: string }>();
  const asset = assetBySymbol(symbol ?? '');
  const [input, setInput] = useState('');

  if (!asset) {
    return (
      <Screen>
        <Text style={styles.body}>{t('error.unknownAsset')}</Text>
      </Screen>
    );
  }

  const check = checkAmount(input, asset.priceCents, wallet.cashCents);

  const review = () => {
    if (!check.ok) return;
    router.push({ pathname: '/review', params: { symbol: asset.symbol, amount: String(check.amountCents) } });
  };

  return (
    <Screen>
      <Stack.Screen options={{ title: t('buy.title', { asset: asset.name }) }} />

      <Card>
        <Text testID={ids.buyPriceText} style={styles.body}>
          {t('buy.price', { symbol: asset.symbol, price: formatUSD(asset.priceCents) })}
        </Text>
        <Text testID={ids.buyCashText} style={styles.muted}>
          {t('buy.available', { amount: formatUSD(wallet.cashCents) })}
        </Text>
      </Card>

      <Text style={styles.label}>{t('buy.amountLabel')}</Text>
      <TextInput
        testID={ids.buyAmountInput}
        style={[styles.input, { fontSize: 28, fontWeight: '600' }]}
        {...inputFits}
        placeholder="0.00"
        placeholderTextColor={colors.muted}
        value={input}
        onChangeText={setInput}
        keyboardType="decimal-pad"
        autoFocus
      />

      {check.ok && (
        <Card>
          <Text testID={ids.buyEstimateText} style={styles.body}>
            {t('buy.estimate', { qty: formatQty(check.qtyMicros), symbol: asset.symbol })}
          </Text>
          <Text testID={ids.buyFeeText} style={styles.muted}>
            {t('buy.fee', { amount: formatUSD(check.feeCents) })}
          </Text>
        </Card>
      )}
      {!check.ok && check.error && <ErrorText testID={ids.buyErrorText}>{check.error}</ErrorText>}

      <Button testID={ids.buyReviewButton} title={t('buy.review')} disabled={!check.ok} onPress={review} />
    </Screen>
  );
}
