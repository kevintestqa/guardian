# Lorule

A release pipeline that proves a rewritten native iOS app behaves exactly like the React Native app it replaces, and blocks any release that doesn't.

> Like Lorule in *A Link Between Worlds*, the new app is a mirror of the old one. Lorule's job is to find every place where the mirror differs.

**Core rule:** Nothing ships unless parity and quality gates pass. AI may explain failures, but it can never change a gate result.

Jira: [LRL-1](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-1)

## Layout

```
contract/            Shared source of truth for both apps
  SPEC.md            Screens, flow, rules, math and reference values
  accessibility-ids.json
  fixtures.json      Fake user, cash, assets and fee rules
apps/
  hyrule/            "Legacy" app: React Native (Expo), bundle com.lorule.hyrule
  lorule/            "Native rewrite": SwiftUI, bundle com.lorule.native (coming next)
```

## Run Hyrule (needs full Xcode + an iOS simulator)

```bash
cd apps/hyrule
npm install
npx expo run:ios        # builds a real app with its own bundle ID (don't use Expo Go)
```

Demo login: `link@hyrule.test` / `triforce`

## Checks

```bash
cd apps/hyrule
npm run typecheck
```
