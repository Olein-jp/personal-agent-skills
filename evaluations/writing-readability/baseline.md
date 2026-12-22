# 改訂前ベースライン

- HEAD: `2c0689916f21b285e5ff2004a7eba1b2f55a185f`（開始時作業ツリー clean）。旧版はこのコミットから復元可能。
- writing SKILL.md blob: `e739a49ab3a8cb71953b80f190ccf32ace8536e9`（指示書の監査値と一致）。
- Codex CLI 0.178.0、ユーザー設定 gpt-6.2-sol / medium。対象2スキルのリンクは既存の正しい参照先。
- 旧版の必読量（wc -lc、ファイル全体のバイト数）: writing SKILL 109行 11878B、style-guide 202行 12962B、notation 92行 6052B、合計403行 30892B。readability SKILL 97行 6097B、診断時は editing-model を追加。
- 旧版の静的診断: 18段階の主手順と詳細チェック、style-guide との重複（体験、用語、根拠、構成・締め）。興味のある初心者を想定する既定値が、明示的な熟練読者指定のない専門媒体に不向き。readability は文体を読みやすさより上位に置くが、writing は表面的模倣より明瞭さ優先とする。両者の保護対象と表面表現の区別が不十分。公開QA・事業記事仕上げの機能分離は既に存在する。
- 代表ケースで比較を試みる。実際の不満原稿は未提供のため、評価用入力は人工例であり実案件・本人の確認済み経験ではない。

独立実行を改訂前に試行（W02、コピーしたスキル、read-only、ephemeral、gpt-6.2-sol / medium）。CLI起動前段階で `failed to initialize in-process app-server client: Operation not permitted (os error 1)`。メモリDBも開けなかった。モデル応答・トークン数は取得できず。他ケースの独立生成は未実行。代替として同一作業コンテキスト内で旧指示を適用した試作を保存する。独立比較・盲検ではないため効果の実証には用いない。

## 実装前に確認した一次資料（2026-12-22）

- [Codex Best practices](https://learn.chatgpt.com/guides/best-practices)、[Build skills](https://learn.chatgpt.com/docs/build-skills)、[Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra): 作業固有の指示・コンテキストの最小化、再利用可能な手順。
- [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills)、[Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex): 行動・成果物を評価し反復改善する。今回の配点は独自。
- [Agent Skills Specification](https://agentskills.io/specification): YAML frontmatter、段階的な参照。
- [公用文作成の考え方](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93650001_02.pdf): 読者・目的に沿う明瞭さの補助。公用文の形式は強制しない。
- [WordPress 日本語翻訳スタイルガイド](https://ja.wordpress.org/team/handbook/translation/translation-style-guide/): 翻訳と表記の参照。筆者の語り口は別。
- [Google 生成AIコンテンツ](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content)、[People-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content): 記事の有用性・信頼性の境界を確認する参考（検索順位を保証しない）。
- 依存確認: book-drafting と book-editing は書籍固有の構成・資料・納品契約を優先し Olein の声を利用。wp-plugin-introduction-writer は製品固有の調査と構成を担当。olein-content-conversion はPLAN/AUDIT/REVISEと導線監査、publication-qaは公開候補成果物のread-only照合。既存呼び出し名と参照パスを維持する。
