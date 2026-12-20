# Impa log-check plant: prediction (written before the run, 2026-12-20)

Plants: Lorule `NSLog` of email + password at sign-in; Hyrule `console.log` of email + password at sign-in.

| App | Predicted finding | Confidence |
|---|---|---|
| Lorule | SEC-LOGS-SENSITIVE, high (password, email) | high: NSLog writes to the unified log |
| Hyrule | SEC-LOGS-SENSITIVE, high (password, email) | **uncertain**: not sure a React Native Release build sends console.log to the unified log |

Unchanged: SEC-APP-SWITCHER (both, medium) and AR-01 (both, info).
