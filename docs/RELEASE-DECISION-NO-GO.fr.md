# Décision de mise en production

## 🔴 NO-GO (publication bloquée)

Traduit à partir des mêmes vérifications que le document en anglais, qui fait référence. Les titres des bugs et les sorties des outils sont cités en anglais, tels qu'ils apparaissent dans leurs sources.

| | |
|---|---|
| Décidé | 2026-12-21 00:43 UTC, par `scripts/release-decision.py` (généré ; ne pas modifier) |
| Commit | `3d37699` |
| Hyrule (RN) / Lorule (SwiftUI) | 1.0.0 / 1.0.0 |
| Appareil | iPhone 17 Pro / iOS 26.5 |
| Preuves | `evidence/release-2026-12-20-d17` |

## Vérifications bloquantes

Chaque ligne doit réussir. Un résultat manquant ou illisible compte comme un échec (fail-closed).

| | Vérification | Décision | Résultat |
|---|---|---|---|
| ✅ | [Les preuves proviennent du code publié](../evidence/release-2026-12-20-d17/gate-run.json) | Epic 4 | L'empreinte `52e6fdac0494` (55 fichiers) correspond à l'exécution du gate, et le code est commité |
| ✅ | [Les deux apps testées en build Release](../evidence/release-2026-12-20-d17/gate-run.json) | D17 | Hyrule et Lorule ont toutes deux été testées en build Release |
| ✅ | [Mirror of Twilight : Parcours standard](../evidence/release-2026-12-20-d17/mirror-report.md) | D6 | 11 points de contrôle · 0 violations de la spécification · 0 écarts de parité |
| ✅ | [Mirror of Twilight : Plus grande taille de texte d'accessibilité](../evidence/release-2026-12-20-d17/mirror-report-largest-text.md) | D8 | 11 points de contrôle · 0 violations de la spécification · 0 écarts de parité |
| ✅ | [Mirror of Twilight : Valeurs limites](../evidence/release-2026-12-20-d17/mirror-report-boundaries.md) | D11 | 27 points de contrôle · 0 violations de la spécification · 0 écarts de parité |
| ✅ | [Mirror of Twilight : Lignes par région](../evidence/release-2026-12-20-d17/mirror-report-locales.md) | D13 | 27 points de contrôle · 0 violations de la spécification · 0 écarts de parité |
| ✅ | [Mirror of Twilight : Pseudo-langue (en-XA)](../evidence/release-2026-12-20-d17/mirror-report-pseudo.md) | D16 | 11 points de contrôle · 0 violations de la spécification · 0 écarts de parité |
| ❌ | [Sécurité : données stockées, presse-papiers, App Transport Security](../evidence/release-2026-12-20-d17/security/security-report.json) | D18 | Hyrule affaiblit App Transport Security (NSAllowsLocalNetworking) |
| ✅ | Divergence des textes entre les apps | D14 | `OK: 2 language(s) en, en-XA · 35 keys · 0 problem(s)` |
| ✅ | Les tables des limites et des régions correspondent à la spécification | D11, D13 | `54/54 rows match the spec` |
| ❌ | Aucun bug critique ou élevé ouvert | D15 | B-21 (élevée): While an accessibility client is active, iOS logs Lorule's … |

## Informatif (ne décide pas)

Bugs ouverts de gravité moyenne ou faible et bugs en cours de vérification (D15 ne bloque que les bugs critiques et élevés ouverts) :

| Bug | Gravité | Statut | Résumé |
|---|---|---|---|
| B-09 | faible | 🔍 investigate | iOS shows "Save Password?" twice for Hyrule, once for Lorule |
| B-10 | moyenne | 🔍 unverified | Hyrule may expose every text element twice to VoiceOver |
| B-11 | moyenne | 🔍 unverified | Review and asset rows may be read in the wrong order |
| B-22 | faible | 🔴 open | Hyrule's App Transport Security allows unencrypted connections to local addresses (NSAllo… |

Le jugement des Sages (Saria, Rauru et la couche IA d'Impa) et la capture d'accessibilité sont informatifs par conception (D7) et ne sont pas lus ici.

## Pourquoi c'est bloqué

- **Sécurité : données stockées, presse-papiers, App Transport Security** (D18): Hyrule affaiblit App Transport Security (NSAllowsLocalNetworking)
- **Aucun bug critique ou élevé ouvert** (D15): B-21 (élevée): While an accessibility client is active, iOS logs Lorule's …

Aucune dérogation n'est possible. Corrigez la cause, relancez le gate complet, exportez, puis régénérez ce document.
