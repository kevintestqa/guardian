// User-facing strings (Nabooru, LRL-12). Each app keeps its own string files; scripts/strings-check.py
// checks that Hyrule's and Lorule's agree key by key. en-XA is the generated pseudo-language (scripts/pseudo.py).
import { Settings } from 'react-native';

import en from './en.json';
import enXA from './en-XA.json';

export type StringKey = keyof typeof en;

const tables: Record<string, Partial<Record<StringKey, string>>> = { en, 'en-XA': enXA };

/**
 * The first of the user's preferred languages that has a table, as iOS picks Lorule's localization from the same
 * list (AppleLanguages, which `-AppleLanguages (en-XA)` overrides at launch). An exact tag wins over its language.
 */
function pickLanguage(): string {
  const preferred: string[] = Settings.get('AppleLanguages') ?? [];
  for (const tag of preferred) {
    if (tables[tag]) return tag;
    const language = tag.split('-')[0];
    if (tables[language]) return language;
  }
  return 'en';
}

const table = tables[pickLanguage()];

/** The string for `key`, with `{name}` placeholders filled from `params`. A key missing from the table falls back to English, never shows itself. */
export function t(key: StringKey, params: Record<string, string> = {}): string {
  return (table[key] ?? en[key]).replace(/\{(\w+)\}/g, (match, name: string) => params[name] ?? match);
}
