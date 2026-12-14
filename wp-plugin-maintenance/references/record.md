# 検証記録と判定

記録はリポジトリ既存の方法で保存する。未指定なら一時ディレクトリに JSON を作り、次回も参照できるよう最終報告に記録の保存先を添える。日時、ブランチ、PHP、変更前後の版、公式情報の取得元、修正、未検証項目、公開方式・URL、取得可能ならモデルも記録できる。秘密情報は除外する。

```bash
python3 -B <skill-dir>/scripts/validate_maintenance.py <record.json>
```

スクリプトは入力値同士を照合する。コマンド、ログ、ファイル、公開先の確認は実行担当が行い、実測値と根拠を転記する。終了コード 0 には RELEASE_PENDING なども含まれるので JSON の `status` を読む。1 は失敗・停止・引き継ぎ、2 は入力不備。公開の開始判定には `can_publish` を使う。

## verify

以下は環境が起動しなかった場合の記録例。実行した項目から追記する。

```json
{
  "mode": "CHECK",
  "phase": "verify",
  "repository": "owner/project",
  "plugin": "plugin-slug",
  "start_commit": "1111111111111111111111111111111111111111",
  "target_wp": "7.2",
  "actual_wp": null,
  "required_tests": ["php_unit"],
  "tests": {
    "install": {"kind": "check", "status": "BLOCKED", "evidence": "環境起動不可。env-start.log"}
  }
}
```

- `actual_wp` には実測値、`runtime_evidence` にはコマンドと出力の参照を入れる。複数環境はすべて対象版との一致を確認する。不一致が一つでもあれば、それが分かるよう記録する。
- `install`、`activate`、`admin`、`main_feature`、`php_logs`、`deactivate` は暗黙の必須項目。`required_tests` は追加の必須 ID の配列。項目を選ぶ根拠を残す。
- `tests` は ID をキーに `kind`（`check` または `suite`）、`status`（PASS / FAIL / SKIPPED / BLOCKED）、`evidence`（コマンド・件数・ログ位置、または省略理由など）を記録する。テストスイートの PASS には、スキップ等を除いた実測の `executed` 件数が要る。
- `escalation` を使う場合は `reason` の[理由コード](model-escalation.md)と `evidence` を入れる。MAINTAIN / PREPARE で新たな更新が不要なら、検証を通したうえで `no_change_evidence` に公開状態と変更不要の根拠を入れる。公開済み候補の再開には下記の `prior` を使う。

## ready

検証記録を候補に合わせて更新し、`phase` を `ready` にする。MAINTAIN では[ローカルにコミットする手順](release-workflow.md#ローカルにコミットするmaintain)を先に済ませる。`tested_revision` に検証したソースのツリー ID、`candidate.revision` にコミットのツリー ID を入れ、`candidate.commit` と照合根拠を添える。PREPARE では一時コピーまたは別インデックスで用意した候補のツリー ID を使う。生成物は、配布に採用する実物のハッシュを別に記録する。

```json
{
  "revision": "2222222222222222222222222222222222222222",
  "commit": "3333333333333333333333333333333333333333",
  "commit_evidence": "git rev-parse <公開 SHA>^{tree} と検証候補の一致を確認",
  "version": "1.2.4",
  "version_fields": {"plugin_header": "1.2.4", "stable_tag": "1.2.4", "zip_plugin_header": "1.2.4"},
  "package": "PASS",
  "package_required": true,
  "package_evidence": "ZIP の構造・版・依存・混入を確認。package.log",
  "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
```

このオブジェクトを `candidate` に入れる。

- `version_fields` には直接読み取った同期対象すべてを入れる。タグ名に接頭辞があれば既存規則どおりに除いた版を記録する。ZIP の項目は ZIP から読み取る。`plugin_header` は必須。Tested up to は WordPress の版なのでこの集合から除く。
- 配布物が不要なら `package_required: false`、`package: "SKIPPED"`、`artifact_sha256: null` と理由を指定する。ZIP が必要な候補は検証完了まで進めない。
- PREPARE では `commit` と `release` を省略できる。MAINTAIN では `previous_version` に公開済み版（初回は null）を入れ、`release.method` に `existing`・`none`・`unknown` と `method_evidence` を入れる。既存手順で公開するには `preflight` の `scope`（未公開機能・ユーザー差分を含まない根拠）、`remote`（対象 ref の再照会結果）、`destination`（既存公開先・経路の確認）、`access`（権限・適用ルールの確認）を記録し、`collision: "clear"` と `collision_evidence` に照会結果を入れる。
- 既存の公開処理がある場合は `release.prior` に照会した `repository`、`plugin`、`target_wp`、`commit`、`artifact_sha256`（ZIP がなければ null）、`state`（`published` / `pending` / `failed`）、`evidence` を入れる。公開と互換性検証の両方の証拠が揃った候補だけを同一条件の完了として記録する。一致を確認できない既存処理は衝突として扱う。

## final

公開操作を開始した MAINTAIN の記録を `final` に進める。`release.outcome` を `published` / `pending` / `failed` とし、`evidence` に Actions・公開先の確認結果を入れる。published では `url` と `observed`（公開先で確認した `version`、`commit`、`artifact_sha256`）を入れる。既存フローで生成し直した公開 ZIP は実物を検証し、その時点で確認済みの候補のハッシュと公開物の実測値を揃える。別候補や確認不能な公開物を検証済みとして記録しない。

| status | 意味 |
| --- | --- |
| VERIFIED / RELEASE_READY | 次の工程へ移れる中間判定 |
| CHECKED / PREPARED | 指定モードで必要な作業が完了 |
| NO_CHANGE | 検証済みで追加の変更・公開が不要 |
| RELEASE_SKIPPED | 既存の公開機構がなく、コミットまで完了 |
| RELEASE_PENDING | 公開の実行・承認・反映待ち |
| SUCCESS | 公開後の確認まで完了 |
| FAILED / BLOCKED | 確認した問題が残存、または検証・公開条件が未充足 |
| ESCALATION_REQUIRED | 上位モデルでの調査・修正が必要 |
