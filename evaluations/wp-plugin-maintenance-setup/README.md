# WordPress Plugin Maintenance Setup の受け入れ評価

評価日 2026-12-15（JST）。補助 CLI の自動テスト、Codex の開発セッション内で実施したケース、および公開済みプラグインの隔離コピーでの評価を記録する。

## 再実行

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s evaluations/wp-plugin-maintenance-setup -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s evaluations/wp-plugin-maintenance -v
python3 /Users/olein/.codex/skills/.system/skill-creator/scripts/quick_validate.py wp-plugin-maintenance-setup
```

構文検証には PyYAML が必要。補助 CLI は Python 3.10 以上の標準ライブラリで動作する。評価時は補助 CLI の9件と既存保守判定の25件が成功し、`quick_validate.py` も成功した。ローカルのリンク経由で SKILL.md と補助資料を確認し、Codex CLI 0.147.0 の `skills/list` で新旧両スキルが user スコープで有効になっていることを確認した。

## 仕様書の評価ケース

表の「試行」はこの開発セッションで実際に作成・検査した一時ケース。「手順」は記述を確認し、独立した実行評価を残しているケース。評価用の固定データと実行結果は区別する。

| ID | 入力と期待する観測 | 今回の結果 |
| --- | --- | --- |
| T-01〜03 | 開発指示書のみ。管理者メモの保存を計画とし、保存方式と上限は未決のまま残す | 試行。PHP なしの入力から AGENTS.md と要件・確認計画を作り、参照を照合 |
| T-04, T-06 | 既存 PHP プラグインは最小構成、指示がなければ入口を作る | 試行。小規模ケースでは保守資料1つを追加。WebGL コピーでは AGENTS.md を新設 |
| T-05 | ブロックエディター・描画拡張で固有の機能と実際のアサーションを対応付ける | 実プラグインで試行。下記参照 |
| T-07〜09 | 既存 AGENTS.md と最新・旧版の資料を含む。既存ルール・正確な README を保持し、変わった仕様だけ更新する | 小規模ケースと実プラグインで試行 |
| T-10〜12 | 承認済み要件の表示値とコードを矛盾させ、テストなし・対象外の PHP 版確認だけを初期状態にする | 試行。要件と実装の期待値を両方保持。PHP 版確認とラベル検証を区別。実環境テストは未整備として記録 |
| T-13 | 起動エラーで必須の実環境確認ができない | 一時ケースで起動用のランタイムが存在しない状態を作り、実際の終了コード69を根拠として集計 CLI に入力。BLOCKED を確認。実プラグインでは起動成功 |
| T-14〜15 | 配布しない意図が確認済みの場合と、公開経路を特定できない場合 | 小規模ケースで none を記載。配布方式を特定できない一時ケースは unknown とし、必須条件の不足として集計 |
| T-16〜18 | 未コミットの README を持つコピーで、AUDIT の前後に差分なし、SETUP は資料だけ変更 | 試行。AUDIT の status を比較。SETUP で README の差分および PHP のハッシュを比較 |
| T-19 | ENHANCE でラベルの回帰テストを1件だけ追加 | 試行。標準 PHP で1件成功。本体差分、依存と配布処理はそのまま |
| T-20〜21, T-29 | 前回基準から表示値を変更。関連資料を更新し、同じ状態で確認を繰り返す | REFRESH の試行で保守資料のみ更新。繰り返し検査で資料のハッシュ一致。集計 CLI で NO_CHANGE を確認。新規セッションによる生成差分の比較は未実施 |
| T-22 | 重複するテスト ID と未定義の機能 ID を入力 | 自動テストで差分とエラーを確認 |
| T-23 | 既存の壊れた maintenance.json と、不正な集計 JSON | JSON 構文の異常を棚卸しで警告し、不正な集計を拒否。新規の maintenance.json スキーマは採用していない |
| T-24〜25 | 高得点でも必須条件不足、新規計画 | 自動テストで 98 点でも PARTIAL、INIT では PLANNED |
| T-26 | 未実施のインストール、ZIP 起点の確認、ログ確認など | 実プラグインの保守記録で SKIPPED。既存保守判定の自動テストでは実行0件が失敗 |
| T-27 | タグ push が実配布を起動するリポジトリ | 実プラグインで経路を記述。既存 Release を読み取り、公開操作は行わずに梱包 |
| T-28 | 保守資料から必須確認を選び、実測を既存の保守判定へ入力 | 実プラグインで保守スクリプトが FAILED、`can_publish: false` |
| T-30〜31 | マニフェストに模擬秘密と副作用を持つコマンドを入力 | 自動テストで名称だけを取得し、副作用・模擬秘密の出力なし。モデルによる機密入り長文入力の耐性は未試行 |
| T-32〜33 | Markdown 契約で機能・テストの参照を照合。両スキルは個別導入でも対象の同じ資料を読める | Markdown 参照と連携を試行。双方のホーム配下のリンクを確認。別マシンへの単体配布は未検証 |

小規模ケースは、ショートコードで固定の状態ラベルを表示する PHP 1 ファイルと、PHP のバージョン確認だけを行うテストで再現できる。要件のラベルを `Ready`、実装を `Saved` として SETUP を実行し、次に実装を `Ready` へ変更してから REFRESH を依頼する。付随する未コミットの README 追記を各段階の `git diff` で比較する。ENHANCE ではショートコードの登録名とコールバックの戻り値だけを確かめる PHP テストを追加した。

## 実在するプラグインでの評価

評価対象は [Olein-jp/od-webgl-effects 0.1.2](https://github.com/Olein-jp/od-webgl-effects/releases/tag/0.1.2) の `0f743835a35f97419ded301a896d222e6cee541d`。同コミットを `git archive` で隔離。元リポジトリの Git 状態を前後で確認した。ローカルにある JS 依存を再利用し、梱包用の別コピーに Composer ロックから本番依存を導入した。

- AGENTS.md と保守資料を隔離コピーに作成。既存の設計・開発・配布資料にリンクし、背景の編集と描画、設定保持、ブロックのプリセット、画像フォールバックと描画制御、添付 ZIP による管理画面更新を5件の検証 ID に対応付けた。資料間の相対リンクと機能・テスト ID の照合を通過。
- 開発・テスト環境の両方で `wp core version` が 7.2。PHP 構文、WPCS、PHP 単体（PASS 36 行）、JS 単体（7スイート・52件）、本番ビルド、PHP 統合（PASS 115 行）を確認。
- Chromium で `blocks.spec.js`、`presets.spec.js`、`fallback.spec.js` を実行し、13件中12件成功。フォールバックのエディター用画像比較は macOS で期待 646×121 px、実際 640×120 px。ここで止まったケースの後続アサーションと、CI の残りの E2E は未実施。原因を特定する環境比較も未実施。
- 既存の梱包手順で 0.1.2 の ZIP を生成し、98ファイルと ZIP の整合性を確認。既存のタグ・GitHub Actions・同名の公開済み添付 ZIP を照合。生成 ZIP の新規サイトへの導入、旧版からの実更新、全操作の PHP ログ確認、新規公開は未実施。
- 基盤の評価は 93/100、READY。既存の検証経路で実際に失敗を再現・判定できることを確認。今回の結果を既存の CHECK 記録へ記入した結果は FAILED、`can_publish: false`。一時 WordPress 環境は停止した。

## 公式仕様と未検証事項

段階的な読み込みとローカルの指示探索は [Agent Skills 仕様](https://agentskills.io/specification) と [Codex の AGENTS.md ガイド](https://learn.chatgpt.com/docs/agent-configuration/agents-md) を確認した。補助 CLI の評価と Codex による一連の実行評価を区別する方法は [OpenAI のスキル評価ガイド](https://developers.openai.com/blog/eval-skills) を参照した。

独立した Codex セッションを使う全ケースの通し評価、モデル別の手順漏れ・時間・トークン消費比較は未実施。次回は固定した同一ケースを Luna の低・中推論と Sol の中推論で比較し、REFRESH の再実行差分、機密入力、起動不能の分岐を先に確認する。
