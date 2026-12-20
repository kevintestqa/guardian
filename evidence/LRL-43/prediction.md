# B-20 fix: prediction (written before the run, 2026-12-20)

| App | Predicted snapshot | Confidence |
|---|---|---|
| Lorule | plain white, no text recognized; SEC-APP-SWITCHER gone | high: SwiftUI redraws on `scenePhase` synchronously enough |
| Hyrule | plain white | **uncertain**: the cover is rendered by JavaScript after AppState changes; iOS might take the snapshot before the JS re-render lands |

Unchanged: AR-01 (info). Gate: 5/5 green (the cover must never show while a test runs; risk: system prompts like "Save Password?" might make the app inactive).
