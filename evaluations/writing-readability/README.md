# 執筆・可読性編集スキルの改訂評価（2026-12-22）

対象: olein-writing-style / editorial-readability。共通評価をこのディレクトリにまとめた。改訂指示書の各ケースを [cases/cases.json](cases/cases.json) に固定し、採点方法を [rubric.md](rubric.md)、開始時点の状態を [baseline.md](baseline.md) に記録した。

## 結果

[比較結果・機能保全表](results.md) を参照。今回の静的回帰検査は通過したが、CLI権限の制約で独立した生成品質評価は未成立。保存した4組の原稿は同じ作業コンテキストで旧・新指示を適用した**参考試作**であり、独立・盲検・反復実験ではない。採用判断には本人確認と実際のCodex実行が必要。

## 再実行（リポジトリルート）

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s evaluations/writing-readability -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s olein-content-publication-qa/tests -v
git diff --check
```

公式 quick_validate.py が利用できる環境では2スキルを検査する。見つかる実行環境で、PyYAMLが入ったPythonを使う。

独立生成を再実行できる環境では、通常利用設定（今回確認した gpt-6.2-sol / medium、変更するなら両版同じ）で、まず W01、W02、R01、R02、W08、R04 等を試す。CLIは利用枠を消費する。次は W02 の例。旧版は記録したHEADのファイル、新版は現在の作業ツリーを別の一時ディレクトリにコピーし、条件と生出力を指定した新規ディレクトリに保存する。

```bash
python3 evaluations/writing-readability/run_case.py before W02 --output /tmp/writing-W02-before
python3 evaluations/writing-readability/run_case.py after W02 --output /tmp/writing-W02-after
```

- 実行ログで正しいローカルコピーと参照資料を読んだか確認する。同名のグローバルスキルが選ばれた実行は無効。実行結果は無断で公開せずログの個人情報・秘密情報を除いてから評価に保存する。
- これは明示的にスキルを読ませる評価で、自動起動の検証ではない。C01 は W03 を各版で生成し、新規スレッドに同版の編集スキルと生成文を渡して比較する。C03 は実際の起動候補を必要に応じて確認し、無関係な作業に起動されないか見る。
- 結果を版名なしの別ファイルにして、評価者に同じルーブリックと入力を渡す。生成担当には期待判定・旧版出力を渡さない。評価を複数回行うなら両版同条件で実施する。
- 実行モデル・推論・スキル読み込み・時間・利用量は取得できた値だけ記録する。失敗や未実行は明記する。機械検査は意味上の捏造・文体・読解品質を自動判定しない。

本人から読みにくかった原稿と修正後の文章を提供された場合、共有許可と匿名化を確認し、なぜ読みやすくなったかを記録して代表ケースに追加する。一回限りの好みを汎用ルールにしない。
