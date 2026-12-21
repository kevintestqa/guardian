# リリース判定

## 🔴 NO-GO（リリース不可）

英語版と同じチェック結果から翻訳しています。正本は英語版です。バグのタイトルとツールの出力は、出典に記載されたとおり英語で引用しています。

| | |
|---|---|
| 判定日時 | 2026-12-21 00:43 UTC、`scripts/release-decision.py` により生成（編集しないでください） |
| コミット | `3d37699` |
| Hyrule (RN) / Lorule (SwiftUI) | 1.0.0 / 1.0.0 |
| デバイス | iPhone 17 Pro / iOS 26.5 |
| エビデンス | `evidence/release-2026-12-20-d17` |

## ブロッキングチェック

すべての行が合格する必要があります。結果が欠けている、または読み取れない場合は不合格とみなします（フェイルクローズ）。

| | チェック | 決定事項 | 結果 |
|---|---|---|---|
| ✅ | [エビデンスがリリース対象のコードから得られている](../evidence/release-2026-12-20-d17/gate-run.json) | Epic 4 | フィンガープリント `52e6fdac0494`（55 ファイル）がゲート実行時と一致し、コードはコミット済みです |
| ✅ | [両アプリを Release ビルドでテスト済み](../evidence/release-2026-12-20-d17/gate-run.json) | D17 | Hyrule と Lorule の両方を Release ビルドでテストしました |
| ✅ | [Mirror of Twilight：標準ジャーニー](../evidence/release-2026-12-20-d17/mirror-report.md) | D6 | チェックポイント 11 件 · 仕様違反 0 件 · パリティ差分 0 件 |
| ✅ | [Mirror of Twilight：最大のアクセシビリティ文字サイズ](../evidence/release-2026-12-20-d17/mirror-report-largest-text.md) | D8 | チェックポイント 11 件 · 仕様違反 0 件 · パリティ差分 0 件 |
| ✅ | [Mirror of Twilight：境界値](../evidence/release-2026-12-20-d17/mirror-report-boundaries.md) | D11 | チェックポイント 27 件 · 仕様違反 0 件 · パリティ差分 0 件 |
| ✅ | [Mirror of Twilight：地域別の行](../evidence/release-2026-12-20-d17/mirror-report-locales.md) | D13 | チェックポイント 27 件 · 仕様違反 0 件 · パリティ差分 0 件 |
| ✅ | [Mirror of Twilight：疑似言語（en-XA）](../evidence/release-2026-12-20-d17/mirror-report-pseudo.md) | D16 | チェックポイント 11 件 · 仕様違反 0 件 · パリティ差分 0 件 |
| ❌ | [セキュリティ：保存データ、ペーストボード、App Transport Security](../evidence/release-2026-12-20-d17/security/security-report.json) | D18 | Hyrule が App Transport Security を弱めています（NSAllowsLocalNetworking） |
| ✅ | アプリ間の文言の不一致 | D14 | `OK: 2 language(s) en, en-XA · 35 keys · 0 problem(s)` |
| ✅ | 境界値と地域のテーブルが仕様と一致している | D11, D13 | `54/54 rows match the spec` |
| ❌ | 未解決の重大（critical）または高（high）のバグがない | D15 | B-21 (高): While an accessibility client is active, iOS logs Lorule's … |

## 参考情報（判定には影響しません）

未解決の中・低のバグ、および検証中のバグ（D15 がブロックするのは未解決の重大・高のバグのみ）：

| バグ | 重大度 | 状態 | 概要 |
|---|---|---|---|
| B-09 | 低 | 🔍 investigate | iOS shows "Save Password?" twice for Hyrule, once for Lorule |
| B-10 | 中 | 🔍 unverified | Hyrule may expose every text element twice to VoiceOver |
| B-11 | 中 | 🔍 unverified | Review and asset rows may be read in the wrong order |
| B-22 | 低 | 🔴 open | Hyrule's App Transport Security allows unencrypted connections to local addresses (NSAllo… |

Sage の判断（Saria、Rauru、Impa の AI レイヤー）とアクセシビリティのキャプチャは設計上参考情報であり（D7）、ここでは読み込みません。

## ブロックされた理由

- **セキュリティ：保存データ、ペーストボード、App Transport Security** (D18): Hyrule が App Transport Security を弱めています（NSAllowsLocalNetworking）
- **未解決の重大（critical）または高（high）のバグがない** (D15): B-21 (高): While an accessibility client is active, iOS logs Lorule's …

判定を上書きする手段はありません。原因を修正し、ゲート全体を再実行してエクスポートしたうえで、この文書を再生成してください。
