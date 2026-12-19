// User-facing strings (Nabooru, LRL-12). Each app keeps its own string files; scripts/strings-check.py
// checks that Hyrule's and Lorule's agree key by key.
import en from './en.json';

export type StringKey = keyof typeof en;

/** The string for `key`, with `{name}` placeholders filled from `params`. */
export function t(key: StringKey, params: Record<string, string> = {}): string {
  return en[key].replace(/\{(\w+)\}/g, (match, name: string) => params[name] ?? match);
}
