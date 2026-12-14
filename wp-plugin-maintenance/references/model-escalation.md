# モデル選択と引き継ぎ

| 作業 | 初期推奨 |
| --- | --- |
| 通常のメンテナンス | GPT-6 Luna / 低 |
| 限定した問題の切り分け | GPT-6 Luna / 中 |
| 互換性問題の原因分析・修正 | GPT-6.2 Sol / 中 |
| 複雑な互換性問題 | GPT-6.2 Sol / 高 |

利用可能なモデルと推論設定は呼び出し元の Codex で確認する。推奨を報告し、モデルの変更は利用者が選択する。利用可能性と費用の根拠は OpenAI の公式案内。推論レベルはこのスキルの初期運用目安。[GPT-6 Luna](https://openai.com/index/introducing-gpt-6-sol-and-luna/)・[GPT-6.2 Sol](https://openai.com/index/introducing-gpt-6-2-astra-sol/)・[モデル選択ガイド](https://developers.openai.com/api/docs/guides/model-selection)。

| 停止して引き継ぐ条件 | 記録の reason |
| --- | --- |
| 同じ原因への修正が2回失敗 | `repeated_failure` |
| Core API の仕様変更 | `core_api` |
| ブロックエディター内部仕様の変更 | `editor_internals` |
| 保存済みマークアップ・属性への影響 | `saved_content` |
| DB の構造変更やデータ移行 | `migration` |
| セキュリティ上の問題 | `security` |
| 複数機能にまたがる修正 | `multiple_features` |
| 根拠のある原因特定ができない | `unknown_cause` |

ESCALATION_REQUIRED にして、対象リポジトリ・WordPress、開始 SHA、現在のブランチ、実行コマンド、エラー要約とログ位置、再現条件、変更ファイルと修正内容、残課題、次の作業と推奨モデルを記録する。別タスク化には必要に応じて `codex-issue-writer` を使う。
