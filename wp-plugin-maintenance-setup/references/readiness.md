# 保守基盤の評価と報告

各項目について根拠と点数を決める。未確認は減点し、項目自体が対象外なら理由付き N/A とする。点数は `獲得点 / 適用項目の満点 × 100` を四捨五入する。90 以上は十分、80 台は日常保守への移行を検討、60〜79 は補強、60 未満は基盤整備を優先する目安。必須条件を別に判定する。

| 項目キー | 満点 | 評価対象 |
| --- | ---: | --- |
| agents | 10 | 有効な AGENTS.md、既存ルールと入口 |
| features | 10 | 機能と期待結果 |
| development | 15 | 開発環境の再現性 |
| wordpress | 10 | Core 指定と実測 |
| coverage | 20 | 主要機能を検証する手段 |
| results | 10 | 実行条件と合否の判定可能性 |
| versioning | 5 | 版管理 |
| release | 10 | 配布方針と根拠 |
| package | 5 | 配布物の検証 |
| consistency | 5 | 資料と実装の一致 |

| 必須条件キー | 満たす基準 |
| --- | --- |
| target | 対象プラグインを一意に特定できる |
| main_features | 必須の主要機能が定義されている |
| environment | WordPress の検証環境が特定できる |
| actual_wp | 使用環境で実際の版を確認できる |
| reproducible_checks | 主要機能の検証手順を再現できる |
| outcomes | 必須テストの成功・失敗を判断できる |
| versioning | 版管理方法が明確 |
| release_conditions | 配布する場合は経路と公開条件が明確 |
| consistent_requirements | 保守に影響する重大な矛盾が残っていない |

## 集計する場合

`python3 <skill-dir>/scripts/validate_setup.py readiness <一時記録.json>` に渡す一時 JSON の構成は以下のとおり。対象の永続ファイルにする必要はない。

- `mode` は実行モード、`changed` は整備による永続差分の有無、`blocked` は環境・権限・重大な矛盾で必要な評価や作業ができない場合に true。
- `scores` は表の全キーと各項目の `{"points": 7, "evidence": "根拠"}`。N/A は `points: null`。
- `gates` は表の全キーと各項目の `{"state": "met", "evidence": "根拠"}`。状態は `met`、`unmet`、`unknown`。配布しない根拠がある場合に限り `release_conditions` に `n/a` を使う。

コードは記録された値を集計する。証拠の真正性や実行結果は担当者が確認する。BLOCKED を優先し、INIT の初期整備は PLANNED、必須条件が揃えば READY、不足があれば PARTIAL。編集モードで基盤が READY 相当かつ変更不要なら NO_CHANGE とし、READY 相当かも報告する。READY は日常保守を始められる状態を示す。公開判断は保守作業時に別途行う。

## 報告順

1. 対象、モード、規模、主要機能、得点と適用満点、必須条件、最終ステータス。
2. 新規・更新・維持した資料と変更理由。AUDIT は指摘と優先順位。
3. 機能別に必須・任意の検証手段と不足を示す。コマンド、環境、実測・件数、PASS / FAIL / SKIPPED / BLOCKED / PLANNED を提示する。
4. 不明事項、矛盾、検証・環境上の制約、保守側に引き継ぐ情報と次の作業を示す。
