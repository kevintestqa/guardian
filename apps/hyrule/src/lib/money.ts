// Integer-only money math, matching contract/SPEC.md ("Math" and "Formatting").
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

/** Validate a typed USD amount against the spec's ordered rules. `error` is null for empty input. */
export function checkAmount(input: string, priceCents: number, cashCents: number): AmountCheck {
  if (input === '') return { ok: false, error: null };
  if (!/^\d+(\.\d{1,2})?$/.test(input)) return { ok: false, error: 'Enter a valid amount.' };

  const [whole, frac = ''] = input.split('.');
  const amountCents = Number(whole) * 100 + Number(frac.padEnd(2, '0'));
  if (amountCents < rules.minBuyCents) {
    return { ok: false, error: `Minimum buy is ${formatUSD(rules.minBuyCents)}.` };
  }

  const fee = feeCents(amountCents);
  if (amountCents + fee > cashCents) {
    return { ok: false, error: `Not enough cash. Available ${formatUSD(cashCents)}.` };
  }
  return { ok: true, amountCents, feeCents: fee, qtyMicros: qtyMicros(amountCents, priceCents) };
}
