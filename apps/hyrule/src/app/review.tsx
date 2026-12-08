// Review + confirm screen. After confirming it shows the completed order.
import { Stack, useLocalSearchParams, useRouter } from 'expo-router';
import { useRef, useState } from 'react';
import { Text } from 'react-native';

import { Button, Card, colors, Screen, styles } from '@/components/ui';
import { assetBySymbol, ids } from '@/lib/contract';
import { feeCents, formatQty, formatUSD, qtyMicros } from '@/lib/money';
import { useWallet } from '@/state/wallet';

function Line({ label, value, testID }: { label: string; value: string; testID: string }) {
  return (
    <Card style={styles.row}>
      <Text style={styles.muted}>{label}</Text>
      <Text testID={testID} style={[styles.body, { fontWeight: '600' }]}>
        {value}
      </Text>
    </Card>
  );
}

export default function Review() {
  const router = useRouter();
  const wallet = useWallet();
  const params = useLocalSearchParams<{ symbol: string; amount: string }>();
  const asset = assetBySymbol(params.symbol ?? '');
  const amountCents = Number(params.amount);
  const [orderId, setOrderId] = useState<string | null>(null);
  const submitting = useRef(false); // blocks a fast double tap from buying twice

  if (!asset || !Number.isInteger(amountCents) || amountCents <= 0) {
    return (
      <Screen>
        <Text style={styles.body}>Invalid order.</Text>
      </Screen>
    );
  }

  const fee = feeCents(amountCents);
  const done = orderId !== null;

  const confirm = () => {
    if (submitting.current) return;
    submitting.current = true;
    setOrderId(wallet.buy(asset.symbol, amountCents));
  };

  return (
    <Screen>
      <Stack.Screen options={{ headerBackVisible: !done, gestureEnabled: !done }} />

      {done ? (
        <Card style={{ alignItems: 'center', paddingVertical: 32 }}>
          <Text style={{ fontSize: 44, color: colors.gold }} accessible={false} aria-hidden>
            ✦
          </Text>
          <Text testID={ids.orderSuccessText} style={[styles.big, { fontSize: 26 }]} accessibilityRole="header">
            Purchase complete
          </Text>
          <Text testID={ids.orderIdText} style={styles.muted}>
            {orderId}
          </Text>
        </Card>
      ) : (
        <>
          <Line label="Asset" value={`${asset.name} (${asset.symbol})`} testID={ids.reviewAssetText} />
          <Line label="Amount" value={formatUSD(amountCents)} testID={ids.reviewAmountText} />
          <Line label="Fee" value={formatUSD(fee)} testID={ids.reviewFeeText} />
          <Line label="Total" value={formatUSD(amountCents + fee)} testID={ids.reviewTotalText} />
          <Line
            label="You get"
            value={`${formatQty(qtyMicros(amountCents, asset.priceCents))} ${asset.symbol}`}
            testID={ids.reviewQtyText}
          />
        </>
      )}

      {done ? (
        <Button testID={ids.orderDoneButton} title="Done" onPress={() => router.dismissTo('/balance')} />
      ) : (
        <Button testID={ids.reviewConfirmButton} title="Confirm purchase" onPress={confirm} />
      )}
    </Screen>
  );
}
