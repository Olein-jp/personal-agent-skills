# personal-agent-skills

個人的に利用する Codex / AI エージェント向けスキルを管理・開発するためのリポジトリです。

このリポジトリでは、スキルそのものは小さく保ち、運用ルールや開発メモはこの README に集約します。各スキルの中には、原則として `SKILL.md` と必要最小限の `agents/`、`scripts/`、`references/`、`assets/` だけを置きます。

## 目的

- よく行う作業をスキルとして再利用できる形にする
- 過去のチャットで固まった作業手順や判断基準を、次回以降の Codex が使える形に整理する
- WordPress 開発、リリース、検証、ドキュメント整備など、自分の反復作業を安定化する
- ローカルの `~/.agents/skills` に導入しやすい形で、個人スキルを Git 管理する

## 管理中のスキル

- `book-drafting`: 書籍の構成、資料、読者像に沿って Markdown 形式の章初稿を作成する
- `book-editing`: 既存の書籍原稿を構成、読者レベル、文体、前後章との整合性から編集する
- `book-fact-check`: 書籍原稿の技術的主張、時点依存情報、URL を一次情報で検証する
- `codex-issue-writer`: Codex が実装しやすい GitHub Issue / PR 作業指示を作成する
- `editorial-readability`: 筆者の意図と文体を保ちながら、既存原稿の可読性を必要箇所だけ整える
- `olein-content-conversion`: 記事の検索意図・情報品質・相談価値・サービスとの関連・導線を根拠付きで監査し、PLAN / AUDIT / REVISEで改善する。導入・使用例・検証方法は [専用README](olein-content-conversion/README.md) を参照
- `olein-content-publication-qa`: オレインデザインの記事成果物を照合し、公開前のBlocking問題、確認待ち、任意改善を判定する
- `olein-writing-style`: Olein らしい日本語文体で記事、告知、説明文を作成する
- `wp-plugin-maintenance`: WordPress の最新安定版との互換性検証から、必要な場合のパッチ更新と既存手順での公開までを進める
- `wp-plugin-maintenance-setup` — 新規・既存プラグインの AGENTS.md、機能とテストの対応、保守・配布手順を整備し、`wp-plugin-maintenance` に引き継ぐ。[利用ガイド](docs/wp-plugin-maintenance-setup.md)
- `wp-plugin-review`: WordPress プラグインを WPCS とセキュリティ中心にレビューし、修正方針と PR 準備情報まで整理する

## 執筆・可読性編集の使い分け

| 依頼 | 推奨スキル |
| --- | --- |
| Olein の声で企画・構成・新規執筆・指定箇所の文体改稿 | `$olein-writing-style` |
| 既存原稿の読みにくい箇所の診断・局所編集・許可範囲の構成編集（他の筆者も可） | `$editorial-readability` |
| 検索意図、相談価値、導線の企画・監査・改善 | `$olein-content-conversion` |
| 公開候補と Brief、調査・根拠等の成果物の照合 | `$olein-content-publication-qa` |

短い告知や見出し案は必要なスキルだけで完結させます。長文・重要記事では、Brief・調査・本人の意見や経験を渡して執筆し、読みにくさが残る場合は別スレッドで可読性レビュー、必要なら公開前QAを行います。最後は筆者が自身の見解と公開内容を確認します。プロジェクトの Task Packet や書籍固有の工程・表記を優先します。

```text
$olein-writing-style を使い、Article Brief と Research に基づいて WordPress 制作者向けの記事を執筆してください。
読者は theme.json とサイトエディターを使った経験があります。筆者の判断は Brief の記述に限定してください。
```

```text
$editorial-readability を使い、指定の原稿をレビューしてください。
読者が読み返さないと理解できない箇所を、事実、判断、条件、出典を保持して修正提案してください。
今回はレビューのみで、原稿ファイルは変更しないでください。
```

明示的に2つを指定する場合は執筆→可読性編集の順に進めます。既存原稿の編集だけなら執筆スキルは不要です。事業サイトの仕上げは対象媒体だけに適用し、CTA・サービス・リンクを創作しません。

評価基準、改訂前後の比較、再実行方法は [執筆・可読性の評価](evaluations/writing-readability/README.md) に収録しています。本人が修正した原稿を追加する場合は、掲載許可・匿名化を確認し、修正前後と理由を回帰ケースにします。単発の表現の好みを全記事の恒久ルールにしません。

## `wp-plugin-maintenance` の利用

対象プラグインのリポジトリで Codex を開き、次のように依頼します。スクリプトの実行には Python 3 が必要です。

```text
$wp-plugin-maintenance を CHECK モードで使い、最新安定版 WordPress との互換性を検証してください。
$wp-plugin-maintenance を PREPARE モードで使い、WordPress の指定版に向けた修正と配布物の検証まで進めてください。
$wp-plugin-maintenance を使い、最新安定版 WordPress 向けのメンテナンスを行ってください。
```

| モード | 作業範囲 |
| --- | --- |
| CHECK | 隔離環境で互換性を検証し、実測値と未検証項目を報告 |
| PREPARE | 必要な修正と版更新、配布物のビルド・検証まで |
| MAINTAIN | 更新が必要な場合はコミットし、既存経路で公開して配布先まで確認。既存経路がなければコミットまで |

通常作業の初期推奨は GPT-6 Luna の低推論、限定的な切り分けは中推論です。互換性の原因解析・修正は GPT-6.2 Sol の中推論、複雑な場合は高推論を目安にします。実行前に Codex 側で選択します。[GPT-6 Luna の公式案内](https://openai.com/index/introducing-gpt-6-sol-and-luna/)・[GPT-6.2 Sol の公式案内](https://openai.com/index/introducing-gpt-6-2-astra-sol/)。

判定スクリプトは記録された実測値と公開条件を照合します。動作ログと公開先は実行担当が確認し、プロジェクト固有のテスト・公開コマンドを使います。環境や証拠不足で必須検証が成立しない場合は公開を停止します。

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s evaluations/wp-plugin-maintenance -v
```

詳細は [スキルの手順](wp-plugin-maintenance/SKILL.md)、[検証記録の形式](wp-plugin-maintenance/references/record.md)、[受け入れ評価](evaluations/wp-plugin-maintenance/README.md) を参照してください。

## `olein-content-publication-qa`の利用

最小の呼び出し例:

```text
$olein-content-publication-qa を使い、Task Packetに指定された記事の公開前QAを行ってください。

指定されたファイルだけから開始し、外部Core Claim、Source Registry、Exact URL、Required Coverage、Author Provenance、媒体固有要件を確認してください。本文は修正せず、QA Reportだけを返してください。
```

機械検査用manifestを用意した場合は、次のコマンドで整合性とStatus優先順位を確認できます。

```bash
python3 olein-content-publication-qa/scripts/validate_publication_qa.py <manifest.json>
```

受け入れテスト:

```bash
python3 -m unittest discover -s olein-content-publication-qa/tests -v
```

初期実装時（2026-08-24）は、T-01〜T-12の全ケースが期待Statusで通過しています。

既知の制限:

- 検証scriptは正規化済みmanifestを検査し、Markdown本文から意味的なRequired CoverageやAuthor Provenanceを自動抽出しない
- URLの形式と成果物間の一致は確認するが、ネットワーク到達性は確認しない
- 過剰探索の防止はスキル指示とScope記録で担保し、script単体ではCodexが読んだ全ファイルを監査できない

## 基本方針

### スキルは短く、実行可能にする

Codex はすでに一般的な知識を持っているため、`SKILL.md` には「この環境・この作業でないと分からないこと」を優先して書きます。

良いスキルに含めるもの:

- いつ使うべきかが分かる `description`
- 実行順序が重要なワークフロー
- リポジトリ固有の検証コマンド
- 失敗しやすい箇所と回避策
- 何度も書き直しているスクリプトやテンプレート

避けるもの:

- 一般論だけの長い説明
- 各スキル内の `README.md` や `CHANGELOG.md`
- チャットの経緯そのもの
- Codex が毎回読む必要のない大量の参考資料

### Progressive Disclosure を守る

スキルは、必要になった情報だけを段階的に読む前提で作ります。

標準構成:

```text
skill-name/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── scripts/
├── references/
└── assets/
```

- `SKILL.md`: 必須。トリガー条件と中核手順を書く
- `agents/openai.yaml`: 推奨。Codex UI 向けの表示名、短い説明、初期プロンプトを書く
- `scripts/`: 何度も使う処理や、手順ミスを避けたい処理を置く
- `references/`: 必要な時だけ読む詳細情報を置く
- `assets/`: テンプレート、画像、雛形など、出力に使う素材を置く

## スキルの作成手順

### 1. 用途を具体化する

まず、次の点を短く整理します。

- どんな依頼でこのスキルを使うか
- どのリポジトリ、サービス、作業領域に関係するか
- 毎回迷いやすい判断は何か
- 成功判定は何か
- 検証に必要なコマンドや画面確認は何か

例:

```text
WordPress プラグインのリリース時に、バージョン同期、ビルド、ZIP 検証、タグ作成、GitHub Actions 確認までを漏れなく実施したい。
```

### 2. スキル名を決める

スキル名は小文字、数字、ハイフンのみを使います。

良い例:

- `wordpress-plugin-release-runbook`
- `wp-issue-verification`
- `github-pr-review-triage`

避ける例:

- `WordPressRelease`
- `release_skill`
- `my awesome skill`

### 3. スキルを初期化する

新規スキルは、Codex の `skill-creator` が提供する初期化スクリプトを使って作成します。このリポジトリ直下に `scripts/` がある前提ではなく、現在の環境では次の場所にあります。

```bash
python3 /Users/olein/.codex/skills/.system/skill-creator/scripts/init_skill.py <skill-name> --path .
```

必要に応じてリソース用ディレクトリも同時に作ります。

```bash
python3 /Users/olein/.codex/skills/.system/skill-creator/scripts/init_skill.py <skill-name> --path . --resources scripts,references,assets
```

このリポジトリ内で開発したあと、完成したスキルごとに `~/.agents/skills` へシンボリックリンクを作成します。

### 4. `SKILL.md` を編集する

`SKILL.md` の frontmatter は、原則として `name` と `description` だけにします。

```markdown
---
name: wordpress-plugin-release-runbook
description: WordPress プラグインのリリース作業を支援する。バージョン同期、ビルド、ZIP 検証、タグ作成、GitHub Actions 確認、デプロイ前後の安全確認が必要なときに使う。
---
```

`description` はスキルの起動条件になるため、特に丁寧に書きます。本文に「いつ使うか」を書いても、スキルが読み込まれる前には参照されないため、起動条件は `description` に入れます。

本文には、実際に次の Codex が作業できる粒度で書きます。

- 最初に確認するファイルや issue
- 安全上の注意
- 実行する順序
- 代表的な検証コマンド
- よくある失敗と切り分け
- 完了条件

### 5. リソースを追加する

繰り返し使うものは、本文に長く貼らずにリソース化します。

- コマンド列が壊れやすい: `scripts/`
- 長い仕様や参照資料が必要: `references/`
- 雛形や素材が必要: `assets/`

`references/` に分けた情報は、`SKILL.md` から「いつ読むべきか」が分かるようにリンクします。

### 6. 検証する

最低限、次を確認します。

```bash
python3 /Users/olein/.codex/skills/.system/skill-creator/scripts/quick_validate.py <path-to-skill-folder>
```

確認観点:

- `SKILL.md` の YAML frontmatter が壊れていない
- `name` とフォルダ名が一致している
- `description` が具体的で、起動条件を含んでいる
- 不要なファイルを増やしていない
- スクリプトを追加した場合、代表ケースで実行済みである

## ローカル Codex への導入

開発中はこのリポジトリで編集し、完成したスキルだけを `~/.agents/skills` に個別のシンボリックリンクとして配置します。

大まかな流れ:

1. このリポジトリでスキルを開発・作成する
2. `SKILL.md` と必要なリソースを整え、検証して完成させる
3. 完成したスキルごとに `~/.agents/skills` へシンボリックリンクを作成する

既存のスキルと共存させるため、`~/.agents/skills` フォルダ全体をこのリポジトリへのリンクに置き換えないでください。スキルごとのフォルダ単位でリンクします。

例:

```bash
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/wordpress-plugin-release-runbook" "$HOME/.agents/skills/wordpress-plugin-release-runbook"
```

同名のスキルがすでにある場合、`ln -s` は失敗します。作成前に確認します。

```bash
ls -ld "$HOME/.agents/skills/wordpress-plugin-release-runbook"
```

リンク済みかどうかは `ls -la` で確認できます。`->` が表示されていればシンボリックリンクです。

```bash
ls -la "$HOME/.agents/skills"
```

安全に作成する例:

```bash
SKILL_NAME="wordpress-plugin-release-runbook"
SOURCE="$PWD/$SKILL_NAME"
DEST="$HOME/.agents/skills/$SKILL_NAME"

mkdir -p "$HOME/.agents/skills"

if [ -e "$DEST" ] || [ -L "$DEST" ]; then
  echo "すでに存在します: $DEST"
else
  ln -s "$SOURCE" "$DEST"
  echo "作成しました: $DEST -> $SOURCE"
fi
```

## 更新の流れ

1. 実際の作業で Codex が迷った点、失敗した点、毎回説明している点をメモする
2. 既存スキルに入れるか、新規スキルに分けるか判断する
3. `SKILL.md` は短く保ち、詳細は `references/` や `scripts/` に逃がす
4. 検証コマンドや完了条件を更新する
5. `quick_validate.py` と必要な実行確認を行う
6. 完成したスキルごとに `~/.agents/skills` へシンボリックリンクを作成する
7. 実際の依頼で使い、また改善する

## チャット由来の知見をスキル化する基準

過去のチャット内容は、そのまま貼るのではなく、次のように抽出して使います。

スキルに入れるべきもの:

- 何度も同じ確認をしている作業
- 特定リポジトリでの正しい検証順序
- 「これを見落とすと危ない」という注意点
- ユーザーの好みとして安定している運用
- 完了条件や報告の仕方

スキルに入れないもの:

- 一度だけの作業ログ
- 古くなりやすい一時的な状態
- 秘密情報、API キー、トークン、個人情報
- まだ検証されていない推測

## 個人スキルで特に大事にすること

### 実際の表面を確認する

ソースコードだけでなく、issue 本文、実行結果、ビルド成果物、画面、GitHub Actions、デプロイ結果など、ユーザーが実際に見る面を確認する手順を重視します。

### 完了条件を明確にする

「実装した」だけではなく、どこまでやれば完了かを書きます。

例:

- テストが通った
- ZIP の中身を確認した
- GitHub Actions が green になった
- バージョン表記が画面に出ている
- issue を close した

### 秘密情報を残さない

スキル、テスト出力、ログ、issue コメント、README には秘密情報を残しません。

特に扱いに注意するもの:

- API キー
- Webhook secret
- 認証 Cookie
- OAuth token
- 本番環境の接続情報

## 推奨レビュー観点

スキルを追加・更新したら、次の観点で見直します。

- そのスキルは本当に必要か
- `description` だけで起動条件が伝わるか
- 本文が長すぎないか
- 一般論ではなく、自分の作業に必要な知識になっているか
- 検証手順が実行可能か
- 古くなった情報を断定していないか
- 他のスキルと責務が重複していないか

## 今後追加したいスキル候補

- WordPress プラグインのリリース手順
- GitHub issue 起点の実装・検証・クローズ手順
- Playwright / screenshot ベースの表示確認
- ドキュメント、ヘルプ、利用規約、プライバシーポリシーの更新
- 依存関係アップデートの安全確認

## 運用メモ

- この README は、このリポジトリ全体の管理方針を書く場所
- 各スキル内には、Codex が作業時に読むための情報だけを置く
- チャットで得た知見は、ログではなく再利用可能な手順に変換してから入れる
- 迷ったら「次回の Codex がこの情報でより安全に、より短く作業できるか」で判断する
