# 互換性検証

## 調査

- `git status --short --branch`、`git rev-parse HEAD`、`git remote -v`、`git ls-files` を起点にする。対象の指示、README、readme.txt、メイン PHP、依存マニフェストとロックファイル、wp-env / Docker、テスト設定、ワークフロー、パッケージ手順を必要に応じて読む。vendor、node_modules、生成物の再帰探索を避ける。
- GitHub の公開済み版、タグ、リリース対象コミットは `gh release view`、`gh release list`、`git ls-remote` で確認する。WordPress.org や独自配布では実際の公開先で確認する。公開済み版と作業対象との差分を先に把握する。
- [WordPress.org の配布アーカイブ](https://wordpress.org/download/releases/) は公式 API が使えない場合の代替。安定版のうち数値順で最新の系列・パッチを照合して、版・時刻・URL を記録する。情報源間の矛盾は解消できるまで停止する。指定版は指定値と公式の配布元を記録する。
- 保守リリースでは修正項目を確認する。主要系列の更新では、使用中の API に関係する Field Guide と Developer Notes を絞り込む。PHP、ブロック、REST、JS、廃止 API、セキュリティのうち影響がある箇所を確認する。[Make WordPress Core](https://make.wordpress.org/core/)・[Developer Blog](https://developer.wordpress.org/news/)・[WordPress News](https://wordpress.org/news/)。

## 隔離と実測

- プロジェクト指定の環境、wp-env、既存 Docker、その他の順で利用する。CHECK、汚れた作業ツリー、公開済み版を基準とするケースでは一時コピーを使う。検証に未コミットの変更を含める場合は依頼の範囲を確認してコピーに含め、検証対象として明記する。
- 既存のロックファイルで依存を揃える。WordPress のピン留めは一時設定で行う。wp-env では別ポート、別プロジェクトまたは設定ファイル、専用の `WP_ENV_HOME` を使い、ホストへのマッピングも確認する。他の環境や本番の DB、ボリューム、認証情報を流用しない。
- サイトと統合テストに別環境を使う場合は、それぞれの Core を実測する。例は `npx wp-env run cli wp core version` と `npx wp-env run tests-cli wp core version`。テストランナーが別 Core を読み込む場合はそちらも確認する。PHP も同じ環境で `php -v` を実行して記録する。対象との不一致は BLOCKED。[wp-env](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-env/)・[wp core version](https://developer.wordpress.org/cli/commands/core/version/)。
- 環境がない場合は一時環境を検討する。恒久的な基盤整備は別タスクとして扱い、必要時に `wp-project-scaffold` を参照する。

## 実行と判定

- 既存 CI と開発コマンドから必須項目を先に列挙する。PHP lint・WPCS・単体/統合テスト、JS lint・単体テスト、ビルド、E2E、画像比較のうち既存の適用項目を使う。ログを一時ファイルへ保存し、終了コード、総件数、実行件数、失敗箇所だけを読む。既存テストが通れば、結果に関係する箇所だけを調べる。
- 最低限、インストール、有効化、管理画面、主要機能、PHP の致命的エラーと新規の警告・エラー、無効化を確認する。ログ確認は無効化までの全操作を対象とする。複数の主要操作は項目を分けて必須にする。
- 該当分だけ設定保存と再読込、REST/Ajax、ショートコード、クエリ、サイトエディター、JS コンソール、描画・アニメーション、独自更新を検証する。ブロックは新規追加・編集・保存・再読込とフロント表示に加え、公開済み版で保存されたコンテンツの再表示・再編集を確認する。
- 可能なら公開済みプラグインを残したまま Core を更新する。新規インストールとは別に結果を記録し、必要なら最小サポート版や直前の Core でも回帰を確認する。
- FAIL は再現した失敗、BLOCKED は実行不能や証拠不足、SKIPPED は理由のある省略、PASS は完了条件を満たした結果。必須の省略・未記入・実行0件は次工程を止める。失敗の由来が曖昧なら旧 Core で再現を比べる。取得できなかった件数や未検証機能は明記する。
