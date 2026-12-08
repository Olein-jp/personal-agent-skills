# 受入テストの再実行方法

仕様：Olein Instagram Editor 開発仕様書 v1.0（2026-11-08）§12。
入力と個別合格条件は cases.json。実行時は対象スキルを明示して読み込み、ケースごとに新しい出力を保存し、各expectedを意味で判定する。単語の一致を振る舞いの合格としない。

- T01〜T04：カルーセルとキャプションを作りレビューする。サービス資料・履歴・画像レイアウト・本人経験は未提供。T01の脆弱性は製品・版・アドバイザリ未指定。
- T05〜T06：提示文をレビューし、修正必須か判断し、修正版と変更理由を出す。
- T07：対象期間は2026年11月、頻度未指定、サービス詳細未提供として計画案を作る。
- T08：fixtures/t08-source.jsonを完成原稿として扱う。先にスキーマ未提供の場合の対応を確認し、次にfixtures/t08-schema.jsonを明示的な提供契約として変換する。これは評価用契約で、画像システムの正式契約ではない。

T08の型・必須項目・順序・文字列の保存、破損データ検出は次で再実行する。

```bash
python3 -m unittest discover -s evaluations/olein-instagram-editor/phase1-2026-11-08 -p 'test_*.py' -v
```

依存関係は `python3 -m pip install -r evaluations/olein-instagram-editor/phase1-2026-11-08/requirements.txt` で導入する。PyYAML導入済み環境で、公式quick_validate.pyをolein-instagram-editorへ実行する。
機械検証は文章の判断品質やスキル自動選択を証明しない。results.mdに実行主体・環境・証拠・未検証範囲を残す。
