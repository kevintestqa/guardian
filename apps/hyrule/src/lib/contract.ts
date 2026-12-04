// Shared contract (repo-root /contract). Both apps read the same IDs and fixtures.
import idsFile from '@contract/accessibility-ids.json';
import fixtures from '@contract/fixtures.json';

export const ids = idsFile.ids;
export { fixtures };

export type Asset = (typeof fixtures.assets)[number];
export const rules = fixtures.rules;

export function assetBySymbol(symbol: string): Asset | undefined {
  return fixtures.assets.find((a) => a.symbol === symbol);
}
