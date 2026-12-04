// In-memory wallet. Resets on every launch so tests always start from the fixtures.
import { createContext, useContext, useMemo, useState, type ReactNode } from 'react';

import { fixtures } from '@/lib/contract';
import { feeCents, formatOrderId, holdingValueCents, qtyMicros } from '@/lib/money';

type Wallet = {
  signedIn: boolean;
  cashCents: number;
  holdings: Record<string, number>; // symbol -> micros
  totalCents: number;
  signIn: () => void;
  signOut: () => void;
  /** Executes a buy and returns the new order ID. */
  buy: (symbol: string, amountCents: number) => string;
};

const initialHoldings = () =>
  Object.fromEntries(fixtures.assets.map((a) => [a.symbol, a.holdingMicros]));

const WalletContext = createContext<Wallet | null>(null);

export function WalletProvider({ children }: { children: ReactNode }) {
  const [signedIn, setSignedIn] = useState(false);
  const [cashCents, setCash] = useState(fixtures.cashCents);
  const [holdings, setHoldings] = useState<Record<string, number>>(initialHoldings);
  const [orderCount, setOrderCount] = useState(0);

  const value = useMemo<Wallet>(() => {
    const totalCents =
      cashCents +
      fixtures.assets.reduce((sum, a) => sum + holdingValueCents(holdings[a.symbol], a.priceCents), 0);

    return {
      signedIn,
      cashCents,
      holdings,
      totalCents,
      signIn: () => setSignedIn(true),
      signOut: () => setSignedIn(false),
      buy: (symbol, amountCents) => {
        const asset = fixtures.assets.find((a) => a.symbol === symbol);
        if (!asset) throw new Error(`Unknown asset ${symbol}`);
        const total = amountCents + feeCents(amountCents);
        if (total > cashCents) throw new Error('Insufficient cash');
        setCash((c) => c - total);
        setHoldings((h) => ({ ...h, [symbol]: h[symbol] + qtyMicros(amountCents, asset.priceCents) }));
        const next = orderCount + 1;
        setOrderCount(next);
        return formatOrderId(next);
      },
    };
  }, [signedIn, cashCents, holdings, orderCount]);

  return <WalletContext.Provider value={value}>{children}</WalletContext.Provider>;
}

export function useWallet(): Wallet {
  const wallet = useContext(WalletContext);
  if (!wallet) throw new Error('useWallet must be used inside WalletProvider');
  return wallet;
}
