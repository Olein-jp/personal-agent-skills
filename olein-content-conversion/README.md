# olein-content-conversion

オレインデザインの記事の有用性、検索意図、相談価値、実在サービス、導線を根拠付きで監査するCodexスキル。数値採点や成果保証は行わない。文体は既存の `olein-writing-style` に任せる。

## 導入

このリポジトリで開発し、完成したフォルダを `~/.agents/skills/olein-content-conversion` にリンクする。既存の同名フォルダを上書きしない。

```bash
ln -s /Users/olein/GitHub/personal-agent-skills/olein-content-conversion "$HOME/.agents/skills/olein-content-conversion"
```

公式の [Build skills](https://learn.chatgpt.com/docs/build-skills) に従う構造。新規スキルが一覧に出なければCodexを再起動する。同名スキルを複数の探索先に重複導入しない。利用環境のスキル一覧から名前・説明・パスを確認する。

## 使い方とプロンプト例

既存記事はAUDITで確認し、人が採用する指摘を選んでからREVISEで差分案を作る。新しい記事はPLANで企画から始める。まずは1記事ずつ実行する。以下の `［…］` を実際の内容に置き換えて使う。

### 既存記事を確認する: AUDIT

```text
$olein-content-conversion をAUDITで使用してください。

対象記事: ［記事URLまたは原稿の保存先］
対象読者: ［誰に向けた記事か］
記事の目的: ［読後に理解・判断・行動してほしいこと］
分析データ: なし
成果物の保存先: ［評価結果を保存するフォルダ］

記事の目的に照らして監査し、根拠と参照箇所、改善提案、未確認事項を示してください。
CTAや経験談の追加は、必要性がある場合だけ提案してください。

原稿は変更せず、結果をMarkdownとJSONで別ファイルに保存し、JSONを検証してください。
最後に、人が優先して確認する点を簡潔にまとめてください。
```

分析データがある場合は「分析データ: なし」をCSV/JSONやSearch Consoleの出力ZIPの保存先に置き換え、対象URL・集計期間・取得日時・絞り込み条件を分かる範囲で添える。1種類から利用でき、不明な項目は不明とする。元データは変更せず、外部共有する範囲は別途確認する。必要項目は [measurement.md](references/measurement.md) を参照。

### 採用した指摘の修正案を作る: REVISE

```text
$olein-content-conversion のREVISEと $olein-writing-style を併用してください。

対象原稿: ［原稿の保存先］
監査結果: ［AUDIT結果の保存先］
採用する指摘ID: ［B-01など］
成果物の保存先: ［修正案を保存するフォルダ］

原稿が監査時と同じ版か確認し、指定した指摘に対応する必要箇所だけ、
変更前・変更後・理由を示してください。筆者の意図・文体・技術情報を保ってください。

元原稿は上書きせず、修正案をMarkdownとJSONで別ファイルに保存し、JSONを検証してください。
公開は行わないでください。
```

差分を確認して採用/保留/棄却を決める。原稿が監査時から変わっていたら、対象版を揃えるか再監査してから修正案を作る。実際の反映は対象と範囲を指定した別の依頼で行う。

### 新しい記事を企画する: PLAN

```text
$olein-content-conversion をPLANで使用してください。

テーマ: ［記事で扱うこと］
対象読者: ［誰に向けた記事か］
記事の目的: ［読後に理解・判断・行動してほしいこと］
手元の材料: ［メモ・一次資料・実体験など。なければ「なし」］
成果物の保存先: ［企画案を保存するフォルダ］

検索意図の仮説、必要な情報、読者の判断材料、構成案、不足調査を整理してください。
自力で対応できる範囲と相談を検討する条件も、テーマに必要な範囲で示してください。

CTAや経験談は必須にせず、未確認の経験・成果・サービスを作らないでください。
本文の執筆前に、企画案をMarkdownとJSONで別ファイルに保存し、JSONを検証してください。
```

原稿、企画、公開URL、匿名化したGSC/GA4/問い合わせのCSVやJSONを必要な範囲で渡す。外部サービスの認証は不要。未取得情報は判断不可として残し、推測で数値やサービスを補わない。監査レポート以外の公開・送信・計測設定変更は含まない。

## 人が最終判断する試験導入

利用範囲は企画・監査・差分提案の補助とし、公開可否やSEO/CV効果の自動判定には使わない。開始時に原稿の保存先と版 (SHA-256等)、スキルのコミットとルール版、監査結果の保存先を固定する。

1. **AUDITを照合する。** 人が記事の読者・目的と、指摘IDの原文・根拠の参照箇所・適用条件を照合する。重要度が読者への具体的な影響に対応しているか、構造品質・実測・未確認動作が分かれているかも確認する。形式検証の合格だけで内容を承認しない。
2. **指摘ごとに採否を決める。** 根拠と目的に合う判断・提案は「採用」、必要証拠や条件が不足すれば「保留」、根拠との不一致や目的に合わない提案は「棄却」とし、理由を残す。採用した判定不可も、実測や動作の確認済みには変えない。
3. **必要な記録を残す。** 判断した指摘と、レビューで新たに見つけた見落としを[確認・指摘記録の雛形](assets/pilot-review-record-template.md)へ記録する。未照合は「評価中」とし、誤検知や見落としがない実績には数えない。同じ問題に複数IDがある場合はまとめて関連付け、問題数を重複計上しない。
4. **REVISEは差分を確認する。** 元監査と原稿の版、beforeの実在、指摘ID・理由とafterの対応を確認し、差分ごとに採用/保留/棄却を決める。意図・文体・技術情報を保ち、無関係な全面改稿や架空の経験・成果・サービスを足していないかを見る。差分の採用と、原稿反映・公開の許可は区別する。既にある対象別の許可を確認して別操作で実行し、自動上書き・自動公開を前提にしない。

記録の「評価区分」は採否・対応状況と分ける。誤検知は、指摘した問題が原文・適用条件・根拠に照らして成立しない場合。見落としは、人が根拠付きで確認した問題を監査が拾わなかった場合。妥当な判定不可は、必要証拠がなく結論を保留する判断が適切だった場合で、見落としや0件の成果とは扱わない。妥当な指摘・要確認も別区分にし、単に提案を採用しないだけで誤検知にはしない。

誤った断定や重要な見落としが見つかったら、該当する条件での採用・反映を保留して、原文と一次資料を再確認する。同条件の既存記録も見直し、原因に応じて対象記事・判断項目・必要入力など利用範囲を絞る。必要な最小修正と同条件の再検証を行い、人が根拠を照合できるまでその範囲を再開しない。未検証の順位・問い合わせ・受注への効果を実績へ加えない。

原稿・問い合わせ原文や個人情報を記録へ複製せず、参照IDと判断に必要な短い要約を使う。実測値や検索語等を共有する場合も公開範囲を確認する。合成例には「合成・記入練習・運用実績ではない」と明示し、実記事の確認結果と混ぜて集計しない。

## 検証用の環境

JSON検証器にはPython 3.10以上と `scripts/requirements.txt` が必要。スキルを読むだけならライブラリは不要。

```bash
python3 -m venv /tmp/olein-content-conversion-venv
/tmp/olein-content-conversion-venv/bin/python -m pip install -r olein-content-conversion/scripts/requirements.txt
/tmp/olein-content-conversion-venv/bin/python olein-content-conversion/scripts/validate-audit.py <result.json>
/tmp/olein-content-conversion-venv/bin/python -m unittest discover -s olein-content-conversion/tests -v
```

新規出力はスキーマ・ルール1.1。既存1.0出力は旧形式のまま検証できる。版番号だけの自動移行はしない。

検証器はネットワークアクセスや記事の上書きを行わない。JSON Schema Draft 2020-12に加えてID、根拠取得状態、全18項目、3領域、モードと差分の整合を検査する。出典の実在・意味・CV因果関係の正しさは別途確認が必要。

## 機能と制限

- PLAN: 記事タイプ、意図、提供情報、判断材料、相談価値、構成、CTA方針、不足調査、仮説。
- AUDIT: 6領域18項目。各項目の根拠・条件・確信度・制限・検証方法を記録。
- REVISE: 監査IDと対応する変更前後の提案。原稿や既存スタイルを無断変更しない。
- 判断の種類はFACT / EVALUATION / HYPOTHESIS / UNVERIFIED。評価状態は適切 / 改善推奨 / 要確認 / 判定不可 / 評価対象外。
- SEO・コンテンツ、コンバージョン導線、読者体験・信頼性の3領域で、構造品質と実測・成果確認を別々に表示。A-01/E-03は部分確認を記録し、未確認動作も残す。点数や成果保証はない。
- 分析データなしでも構造監査は可能だが実際のSEO/CV成果は認定できない。
- 「WordPress健康診断」の独立サービスとしての提供条件は未確認。既存の基本チェックの範囲から商品名・料金・納品物を推測しない。
- CTAの最適位置・詳しさとCVの関係等にはサイト固有の実測が必要。一般公式資料では効果を確定できない。
- 初期版はモデルの意味判断を使うスキルであり、キーワード検出だけで記事を自動採点するプログラムではない。分析サービスへの自動接続・大規模バッチ処理・実験運用は未実装。

## 作成ファイルと役割

| パス | 役割 |
|---|---|
| `SKILL.md` | 起動条件・共通手順・3モード・責務分担 |
| `agents/openai.yaml` | UI名・説明・呼び出し例、自動選択は既定の有効 |
| `references/evidence-policy.md` | 根拠の順位・取得状態・判断分類・禁止事項 |
| `references/content-types.md` | 記事タイプと適用基準の調整 |
| `references/audit-rules.md` | 判定手順・ID安定性・重要度・領域集約 |
| `references/audit-rules.json` | 18項目の監査対象・根拠・合否・不明条件・確信度・改善確認の正本 |
| `references/service-mapping.md` | 開発時の公式サービス確認範囲と未確認事項 |
| `references/sources.md` | 確認した公式資料のURL・箇所・日時精度・限界、環境調査 |
| `references/measurement.md` | GSC/GA4/問い合わせの項目・取得条件・集計・検証計画 |
| `references/output-contract.md` | Markdown/JSONの対応・正式出力仕様 |
| `schemas/audit-result.schema.json` | 1.1版の出力スキーマ |
| `schemas/audit-result.v1.0.schema.json` | 過去の1.0出力を検証する凍結スキーマ |
| `assets/audit-report-template.md` | 人向けレポートの雛形 |
| `assets/pilot-review-record-template.md` | 試験導入の採否・誤検知・見落とし・判定不可の記録雛形と既存実記事の記入確認 |
| `scripts/validate-audit.py` | 構造と参照整合の検査。終了コード0=合格、1=不整合、2=読込/依存エラー |
| `scripts/requirements.txt` | 検証器の依存関係 |
| `tests/test_validate_audit.py` | 構造回帰・破損入力の自動検査 |
| `tests/test_partial_results.py` | 1.1の部分確認・範囲別集約と1.0互換性の検査 |
| `tests/test-cases.md` | A〜Hの入力・期待結果・合格条件・禁止事項との対応 |
| `tests/results.md` | 実行結果、意味レビューと自動検査の区別 |
| `tests/fixtures/cases.json` | ケースの指定条件・合成事業資料・期待状態 |
| `tests/fixtures/analytics-f.json` | Fの期間・母数・イベント定義を含む合成データ |
| `tests/fixtures/official-updating-note.md` | Dで使う公式更新資料の開発時要約と適用限界 |
| `tests/fixtures/article-A.md`, `article-B.md`, `article-C.md`, `article-D.md`, `article-E.md`, `article-F.md`, `article-G.md`, `article-H.md` | ケースごとの合成記事・企画 |
| `tests/results/case-A.json`, `case-B.json`, `case-C.json`, `case-D.json`, `case-E.json`, `case-F.json`, `case-G.json`, `case-H.json` | 8件の正規化された限定レビュー参照出力 |
| `tests/results/case-A.md`, `case-B.md`, `case-C.md`, `case-D.md`, `case-E.md`, `case-F.md`, `case-G.md`, `case-H.md` | 同じ8件の人向けレポート |
| `README.md` | 導入・使用・ファイル構成・制約 |

## 今後の改善

匿名化した実記事と実測データでの運用評価、独立した新規依頼による意味評価、正式な健康診断仕様の確認、計測定義の標準化を優先する。実データで必要性が分かってからCSV正規化やレポート生成の自動化を追加する。

## 独立実行による評価

3つの新しい会話で4本の合成原稿を監査し、3記事タイプと機能組み合わせの境界を確認した。人による根拠・判定・重複指摘のレビューと集計は [Issue #1の評価記録](../evaluations/olein-content-conversion/issue-1-independent-2026-10-30/README.md) を参照。少数の固定ケースの結果であり、未知の記事の精度やSEO/CV効果を保証しない。
