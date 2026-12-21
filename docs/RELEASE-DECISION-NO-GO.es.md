# Decisión de publicación

## 🔴 NO-GO (publicación bloqueada)

Traducido a partir de las mismas comprobaciones que el documento en inglés, que es la referencia. Los títulos de los bugs y la salida de las herramientas se citan en inglés, tal como aparecen en sus fuentes.

| | |
|---|---|
| Decidido | 2026-12-21 00:43 UTC, por `scripts/release-decision.py` (generado; no editar) |
| Commit | `3d37699` |
| Hyrule (RN) / Lorule (SwiftUI) | 1.0.0 / 1.0.0 |
| Dispositivo | iPhone 17 Pro / iOS 26.5 |
| Evidencia | `evidence/release-2026-12-20-d17` |

## Comprobaciones bloqueantes

Todas las filas deben pasar. Un resultado que falta o no se puede leer cuenta como fallo (fail-closed).

| | Comprobación | Decisión | Resultado |
|---|---|---|---|
| ✅ | [La evidencia proviene del código que se publica](../evidence/release-2026-12-20-d17/gate-run.json) | Epic 4 | La huella `52e6fdac0494` (55 archivos) coincide con la ejecución del gate, y el código está en un commit |
| ✅ | [Ambas apps probadas como compilaciones Release](../evidence/release-2026-12-20-d17/gate-run.json) | D17 | Hyrule y Lorule se probaron como compilaciones Release |
| ✅ | [Mirror of Twilight: Recorrido estándar](../evidence/release-2026-12-20-d17/mirror-report.md) | D6 | 11 puntos de control · 0 infracciones de la especificación · 0 diferencias de paridad |
| ✅ | [Mirror of Twilight: Tamaño de texto de accesibilidad más grande](../evidence/release-2026-12-20-d17/mirror-report-largest-text.md) | D8 | 11 puntos de control · 0 infracciones de la especificación · 0 diferencias de paridad |
| ✅ | [Mirror of Twilight: Valores límite](../evidence/release-2026-12-20-d17/mirror-report-boundaries.md) | D11 | 27 puntos de control · 0 infracciones de la especificación · 0 diferencias de paridad |
| ✅ | [Mirror of Twilight: Filas por región](../evidence/release-2026-12-20-d17/mirror-report-locales.md) | D13 | 27 puntos de control · 0 infracciones de la especificación · 0 diferencias de paridad |
| ✅ | [Mirror of Twilight: Pseudoidioma (en-XA)](../evidence/release-2026-12-20-d17/mirror-report-pseudo.md) | D16 | 11 puntos de control · 0 infracciones de la especificación · 0 diferencias de paridad |
| ❌ | [Seguridad: datos almacenados, portapapeles, App Transport Security](../evidence/release-2026-12-20-d17/security/security-report.json) | D18 | Hyrule debilita App Transport Security (NSAllowsLocalNetworking) |
| ✅ | Divergencia de textos entre las apps | D14 | `OK: 2 language(s) en, en-XA · 35 keys · 0 problem(s)` |
| ✅ | Las tablas de límites y regiones coinciden con la especificación | D11, D13 | `54/54 rows match the spec` |
| ❌ | Ningún bug crítico o alto abierto | D15 | B-21 (alta): While an accessibility client is active, iOS logs Lorule's … |

## Informativo (no decide)

Bugs abiertos de severidad media o baja y bugs aún en verificación (D15 solo bloquea los críticos y altos abiertos):

| Bug | Severidad | Estado | Resumen |
|---|---|---|---|
| B-09 | baja | 🔍 investigate | iOS shows "Save Password?" twice for Hyrule, once for Lorule |
| B-10 | media | 🔍 unverified | Hyrule may expose every text element twice to VoiceOver |
| B-11 | media | 🔍 unverified | Review and asset rows may be read in the wrong order |
| B-22 | baja | 🔴 open | Hyrule's App Transport Security allows unencrypted connections to local addresses (NSAllo… |

El criterio de los Sabios (Saria, Rauru y la capa de IA de Impa) y la captura de accesibilidad son informativos por diseño (D7) y no se leen aquí.

## Por qué está bloqueada

- **Seguridad: datos almacenados, portapapeles, App Transport Security** (D18): Hyrule debilita App Transport Security (NSAllowsLocalNetworking)
- **Ningún bug crítico o alto abierto** (D15): B-21 (alta): While an accessibility client is active, iOS logs Lorule's …

No hay forma de anularlo. Corrija la causa, ejecute el gate completo, exporte y vuelva a generar este documento.
