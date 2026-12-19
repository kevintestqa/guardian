// Integer-only money math, matching contract/SPEC.md ("Math" and "Formatting").
import { t } from '@/i18n';

import { rules } from './contract';

const MICROS = 1_000_000;

export function formatUSD(cents: number): string {
  const dollars = Math.floor(cents / 100);
  const rem = String(cents % 100).padStart(2, '0');
  const withCommas = String(dollars).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return `$${withCommas}.${rem}`;
}

export function formatQty(micros: number): string {
  const whole = Math.floor(micros / MICROS);
  const frac = String(micros % MICROS).padStart(6, '0').replace(/0+$/, '');
  return frac ? `${whole}.${frac}` : String(whole);
}

export function feeCents(amountCents: number): number {
  return Math.max(rules.minFeeCents, Math.floor((amountCents + 50) / 100));
}

export function qtyMicros(amountCents: number, priceCents: number): number {
  return Math.floor((amountCents * MICROS) / priceCents);
}

export function holdingValueCents(holdingMicros: number, priceCents: number): number {
  return Math.floor((holdingMicros * priceCents) / MICROS);
}

export function formatOrderId(n: number): string {
  return rules.orderIdPrefix + String(n).padStart(rules.orderIdDigits, '0');
}

export type AmountCheck =
  | { ok: true; amountCents: number; feeCents: number; qtyMicros: number }
  | { ok: false; error: string | null };

/**
 * The region's decimal separator, which is what the decimal keypad types (D12): "," in de_DE.
 * Hermes on iOS has `format` but not `formatToParts`, so read it from 1.5 formatted in the region.
 */
export function localeDecimalSeparator(): string {
  return new Intl.NumberFormat().format(1.5).replace(/\d/g, '') || '.';
}

/** Validate a typed USD amount against the spec's ordered rules. `error` is null for empty input. */
export function checkAmount(
  typed: string,
  priceCents: number,
  cashCents: number,
  decimalSeparator: string = localeDecimalSeparator(),
): AmountCheck {
  if (typed === '') return { ok: false, error: null };
  // Only the region's separator is accepted: in de_DE "." groups thousands, so "1.500" is ambiguous.
  if (decimalSeparator !== '.' && typed.includes('.')) return { ok: false, error: t('amount.invalid') };
  const input = typed.split(decimalSeparator).join('.');
  if (!/^\d+(\.\d{1,2})?$/.test(input)) return { ok: false, error: t('amount.invalid') };

  const [whole, frac = ''] = input.split('.');
  const amountCents = Number(whole) * 100 + Number(frac.padEnd(2, '0'));
  if (amountCents < rules.minBuyCents) {
    return { ok: false, error: t('amount.minimum', { amount: formatUSD(rules.minBuyCents) }) };
  }

  const fee = feeCents(amountCents);
  if (amountCents + fee > cashCents) {
    return { ok: false, error: t('amount.notEnough', { amount: formatUSD(cashCents) }) };
  }
  return { ok: true, amountCents, feeCents: fee, qtyMicros: qtyMicros(amountCents, priceCents) };
}
