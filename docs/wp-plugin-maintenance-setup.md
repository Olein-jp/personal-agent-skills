# WordPress Plugin Maintenance Setup 利用ガイド

新規プラグインの開発指示書や既存プラグインの実装をもとに、開発・検証・保守を引き継げる資料を整えます。小規模な PHP プラグインから、ブロックエディター、JavaScript、外部連携を含むプラグインまで対象にできます。

## 導入と呼び出し

このスキルのディレクトリを取得し、リポジトリのルートで次を実行します。

```bash
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/wp-plugin-maintenance-setup" "$HOME/.agents/skills/wp-plugin-maintenance-setup"
```

同名の項目がある場合はリンク先を調べ、異なる項目を上書きせずに確認してください。対象のプラグインで Codex を開き、スキルを指定して依頼します。補助スクリプトには Python 3.10 以降が必要です。

| モード | 依頼例 |
| --- | --- |
| INIT | `$wp-plugin-maintenance-setup を INIT で使い、添付の開発指示書から AGENTS.md と要件・検証計画を整えてください。` |
| SETUP | `$wp-plugin-maintenance-setup を使い、このプラグインの保守基盤を整えてください。` |
| AUDIT | `$wp-plugin-maintenance-setup を AUDIT で使い、ファイル変更なしで不足点と優先順位を報告してください。` |
| ENHANCE | `$wp-plugin-maintenance-setup を ENHANCE で使い、設定の保存と再表示を既存のテスト環境で検証できるようにしてください。` |
| REFRESH | `$wp-plugin-maintenance-setup を REFRESH で使い、設定追加後の差分を確認して資料を更新してください。` |

明示指定がなければ、開発指示書のみで INIT、未整備の既存プロジェクトで SETUP、整備済みのプロジェクトで REFRESH を選びます。変更を伴わない評価依頼は AUDIT、基盤追加には明示依頼が必要です。

## 利用例

**新規開発**では開発指示書を用意し、必要なら `wp-project-scaffold` で開発環境を作ります。実装や Git がなくても INIT を使えます。作成した指示・要件・検証計画に沿って開発、テストし、REFRESH で現在の動作と同期します。品質確認は `wp-plugin-review` を使い、レビュー後の変更も資料に反映します。その後の Core 互換性検証と既存経路でのリリースは `wp-plugin-maintenance` が担当します。

**既存プラグイン**では SETUP で資料と実際のコマンド・テストを照合します。追加する検証が決まったら ENHANCE で範囲を指定し、AUDIT で再評価します。保守を開始するときは、まず `wp-plugin-maintenance` の CHECK で対象 Core に対して実測できます。

**開発途中**では機能追加、仕様変更、廃止、検証・配布方式の変更後に REFRESH を使います。前回の解析コミットや対象 PR が分かれば依頼に添え、未コミット差分を含めたい場合はその範囲も示します。

## 成果物と評価

AGENTS.md は開発時の入口です。規模に合わせて保守資料に集約するか、要件・機能仕様・設計・開発・テスト・配布の資料へ分けます。既存 README は利用者向けの情報を優先し、正確な既存資料は参照して活用します。

Maintenance Contract は、対象の識別、Core の指定と実測方法、主要機能と必須・任意の確認、版同期、梱包、公開前後の条件を既存資料から読めるようにする取り決めです。小規模では Markdown の資料 1 つでも運用できます。詳細は [Maintenance Contract](../wp-plugin-maintenance-setup/references/maintenance-contract.md) にあります。

評価は、開発環境の再現性、主要機能の検証、版・配布情報など適用項目を100点に換算し、必須条件も個別に確認します。READY は保守開始の目安、PARTIAL は不足あり、PLANNED は初期計画、BLOCKED は具体的な阻害要因あり、NO_CHANGE は基盤が整っていて編集不要です。保守時は対象環境であらためて検証します。[評価基準](../wp-plugin-maintenance-setup/references/readiness.md)

## モデルの目安

| 作業 | 初期候補 |
| --- | --- |
| INIT・SETUP・ENHANCE | GPT-6.2 Sol・中 |
| 複雑な初回解析 | GPT-6.2 Sol・高 |
| AUDIT | GPT-6 Luna・低〜中 |
| 小規模な REFRESH | GPT-6 Luna・低 |
| 複雑な REFRESH | GPT-6.2 Sol・中 |

利用できるモデルを実行前に Codex 側で選びます。初期候補は公式案内に基づく運用目安です。本スキルでのモデル比較は未実施です。[OpenAI のモデル選択ガイド](https://developers.openai.com/api/docs/guides/model-selection)

## 制限とトラブルシューティング

- 専用環境の起動には対象の開発ツール、Docker などが必要です。起動できない場合、コマンドの検出結果と実測できなかった項目を報告します。コマンドの実行前に対象環境と副作用を確認し、本番・秘密・既存差分を保護します。セットアップ中は公開操作を行いません。
- ファイル棚卸し・整合性・スコアは機械的に確認できます。仕様の妥当性、実際のアサーション、実行環境、公開経路の確認は Codex または担当者が根拠から判断します。
- スキルが見つからない場合はリンク先の SKILL.md が読めるか確認して新しい Codex セッションを開始します。AGENTS.md が参照されない場合は適用階層の上書き指示を確認します。
- REFRESH の基準が消失した場合は関連範囲を SETUP 相当で調査します。モノレポで候補が複数ある場合は対象プラグインを指定します。
- 評価結果と再実行方法は [受け入れ評価](../evaluations/wp-plugin-maintenance-setup/README.md) を参照してください。
