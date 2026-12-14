# 修正、ビルド、公開

## 候補を作る

1. 公開済み版と検証対象の差分と過去の結果を照合する。対象 Core、プラグイン、コミット、公開済み成果物が一致し、必要な検証と公開が確認済みなら NO_CHANGE。Tested up to は検証記録の代用にしない。必要なら CHECK 相当を再実行する。実装変更も互換性メタデータの更新も不要なら新しい版を作らない。
2. 原因が明確な互換性問題だけを修正し、関連テストと回帰テストを再実行する。設定・データ、旧サポート範囲、セキュリティ検証、テストやログを維持する。影響の大きい変更やセキュリティ上の問題は [引き継ぎ条件](model-escalation.md) を参照し、防御的なレビューが必要なら `wp-plugin-review` を使う。
3. 必須検証が通ってから既存の版管理手順を使う。規則がなく通常の SemVer ならパッチを上げる。メイン PHP、内部定数、Stable tag、ルートパッケージとロックファイル内のルート定義、更新 API、配布物・タグなど、既存方式の同期対象を特定する。依存パッケージ版と最低要件は維持する。変更履歴は実際の差分を記載する。
4. Tested up to は実測済みの対象に合わせる。WordPress.org では通常は `major.minor` を使い、プレリリースを記載しない。配布方式固有のルールを優先する。[Plugin Readmes](https://developer.wordpress.org/plugins/wordpress-org/how-your-readme-txt-works/)。
5. 既存のビルド・パッケージ手順を実行する。ZIP は展開前に一覧を取り、想定のディレクトリとメイン PHP、版、ビルド済みファイル、本番依存、翻訳、ライセンスを確認する。開発用設定、テスト、秘密情報、作業ディレクトリへの書き込みを招く意図しないエントリの混入があれば FAIL。可能ならクリーンな WordPress に実物の ZIP をインストールし、有効化と主要機能を確認する。CI だけで ZIP を作る場合も、既存手順で候補をローカルまたは非公開の検証ジョブで生成・検証できるか確認する。
6. 版変更後の候補を再検証し、テストしたツリー ID と ZIP の SHA-256 を記録する。PREPARE は `ready` を判定して成果物を報告する。MAINTAIN は公開範囲を確定してメンテナンス差分だけをコミットする。検証したツリーとコミットのツリーが一致することを確認する。

## 公開する

- 指示、リリース履歴、タグ、GitHub Actions のトリガー・公開ジョブ、WordPress.org への SVN または既存アクション、独自配布・更新経路を照合する。タグで公開するワークフローを直接の `gh release create` と併用すると二重公開になり得る。既存経路だけを使う。経路がない場合はコミット後に RELEASE_SKIPPED。経路が曖昧なら BLOCKED。
- `ready` の直前に対象リポジトリ、ブランチ、タグ予定名、コミット、公開先、差分、権限、リモートの競合、同名のタグ・ドラフト・リリース・ジョブを再照会する。通信・認証エラーは未存在確認に使えない。タグは注釈付きタグの参照先まで比較する。
- 同名の処理があれば既存の公開を照合する。別コミットや別成果物なら停止。同じ候補で実行中または承認待ちなら RELEASE_PENDING。同じ対象の検証と公開が完了済みなら NO_CHANGE。タグやリリースの強制上書き・自動削除を行わない。失敗時は記録を確認して既存手順の復旧経路を使う。
- `can_publish: true` の後、通常のコミット・PR・マージ・タグ・push・公開のうち既存手順に必要な操作を行う。MAINTAIN の依頼範囲と承認・保護ルールに従う。PR のマージや CI ビルドで候補の実体が変わったら照合と検証をやり直す。

## 公開を確認する

- `gh run list` と `gh run view` で対象 SHA・タグのジョブを確認し、実行中なら条件が確定するまで追跡する。公開先で版、タグのコミット、配布ファイル、実際の ZIP の内容と版・ハッシュ、更新 API を照合する。CI が ZIP を再ビルドしてハッシュが異なる場合は、公開された実物を検証して差異の根拠を記録する。
- WordPress.org はプラグインページと配布版を確認する。Release Confirmation が必要な場合は運用上の承認を待つ。ログ失敗は FAILED、承認・実行・反映待ちは RELEASE_PENDING。すべての照合が完了したら `final` で SUCCESS を判定する。[GitHub Actions](https://docs.github.com/en/actions)・[GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github)・[WordPress.org Release Confirmation](https://developer.wordpress.org/plugins/wordpress-org/release-confirmation-emails/)。
