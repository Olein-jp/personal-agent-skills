# WordPress Plugin Maintenance の受け入れ評価

評価日 2026-12-14（JST）

## 再実行

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s evaluations/wp-plugin-maintenance -v
python3 /Users/olein/.codex/skills/.system/skill-creator/scripts/quick_validate.py wp-plugin-maintenance
```

`quick_validate.py` は PyYAML を含む Python で実行する。補助スクリプト本体は標準ライブラリで動く。

## 判定テスト

25テストで要件 T-01〜T-23 を確認した。T-10 と T-17 は同じ一時 Git リポジトリに利用者の編集を用意し、CHECK の CLI 実行前後でステータスと差分を比較した。公開操作は行わず、公開状態と候補の照合を固定データで検証した。

| 要件 | 検証内容 |
| --- | --- |
| T-01〜T-04 | 安定版選択、プレリリース混在、数値順の系列比較、タイムアウト・HTTP・DNS・JSON エラーで停止 |
| T-05〜T-09 | Core 不一致、成功時の工程移行、必須項目の失敗、起動不能、公開機構なし |
| T-10〜T-15 | 利用者差分の維持、版不一致、更新不要、衝突、Actions 失敗、承認待ち |
| T-16〜T-20 | 引き継ぎ、CHECK、PREPARE、配布物不備、主要機能未検証 |
| T-21〜T-23 | 公開範囲・検証ツリー不明、実行0件、同一の公開済み成果物 |
| 追加 | 矛盾した公式応答、公開結果と候補の照合、同じプラグイン版での再公開停止 |

## 実環境と導入

- WordPress.org の Core Version Check API をスクリプトから取得し、安定版 **7.2** と取得元を確認。取得時刻は **14:06 JST**。[WordPress.org API](https://api.wordpress.org/core/version-check/1.7/)。
- `skill-creator` の構文検証を通過。ローカルのシンボリックリンクを作成し、リンク経由で SKILL.md を読めること、Codex CLI 0.147.0 の `skills/list` で user スコープの有効なスキルとして認識されることを確認。
- OpenAI の公式情報を根拠に、通常運用は GPT-6 Luna、複雑な修正は GPT-6.2 Sol を初期推奨にした。モデル一覧の取得では CLI のキャッシュ解析エラーが発生した。モデル切り替えによる成功率・利用量・所要時間の比較は未実施。[Luna の公式情報](https://developers.openai.com/api/docs/models/gpt-6-luna)・[Sol の公式情報](https://developers.openai.com/api/docs/models/gpt-6.2-sol)。

## 実プラグインでの CHECK

`Olein-jp/od-webgl-effects` の公開安定版は 0.1.0。実行対象はローカル HEAD `6b03635fc29bec86c8acb6f8ea98e69d21d03ca4`（0.1.1）のコミット内容を展開した一時コピー。元のリポジトリで編集・コミット・タグ・push・公開は行わなかった。

| 項目 | 結果 |
| --- | --- |
| WordPress・PHP | 開発サイトとテストサイトで WordPress 7.2、開発サイトの CLI で PHP 8.1.34 |
| PHP | 構文と WPCS が通過。単体の PASS 出力36件、実際の WordPress 上の統合テストの PASS 出力115件 |
| JavaScript・ビルド | 単体7スイート・52件とプロダクションビルドが通過 |
| Chromium E2E | CI 指定の33件を初回と残りの追試で実行。24件成功、9件が macOS の画像比較で失敗 |
| WordPress 6.9 での比較 | 同じソースとブラウザで `mesh-gradient` の代表ケースを再実行し、1件成功。7.2 では期待画像 646×122 px に対して実画像 640×120 px。残り8件の6.9での比較と画像差分の原因特定は未実施 |
| パッケージ | 別の一時コピーで本番依存を揃え、既存パッケージコマンドで 0.1.1 の ZIP（79ファイル）を生成。ヘッダー・Stable tag・package.json の版一致を既存コマンドで確認 |
| ZIP 実機確認 | 未インストールの WordPress 7.2 に ZIP を導入。有効化、管理画面・編集プレビュー・保存を確認する E2E 1件、無効化が成功。操作後の PHP デバッグログに記録なし |
| 最終判定 | 実測結果を CHECK の JSON に入力し、`FAILED`、`can_publish: false`、終了コード1を確認 |

公開と承認待ちの分岐は固定データで評価した。本番の公開、公開済み 0.1.0 からのアップグレード、構成の異なる実プラグインでの評価は未実施。

次回は画像比較の前提（テーマ、ブラウザ、ビューポート）を揃えて WordPress 6.9 / 7.2 の全失敗ケースを比較する。同一の隔離ケースでモデル別の所要時間・利用量・手順漏れを計測する。
