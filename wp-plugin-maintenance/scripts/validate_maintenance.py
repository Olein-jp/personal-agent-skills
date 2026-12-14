#!/usr/bin/env python3
"""正規化した検証記録を判定する。Git や外部公開先には書き込まない。"""

import argparse
import json
import re
import sys

from resolve_wp_version import PRERELEASE, STABLE

MODES = ("CHECK", "PREPARE", "MAINTAIN")
RESULTS = ("PASS", "FAIL", "SKIPPED", "BLOCKED")
REQUIRED = {"install", "activate", "admin", "main_feature", "php_logs", "deactivate"}
ESCALATIONS = {
    "repeated_failure", "core_api", "editor_internals", "saved_content", "migration",
    "security", "multiple_features", "unknown_cause",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def is_wp_version(value):
    return has_text(value) and bool(STABLE.fullmatch(value) or PRERELEASE.fullmatch(value))


def is_commit(value):
    return has_text(value) and bool(re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", value))


def is_digest(value):
    return has_text(value) and bool(re.fullmatch(r"[a-f0-9]{64}", value))


def result(status, reason, can_publish=False):
    return {"status": status, "can_publish": can_publish, "reason": reason}


def check_tests(required, tests):
    require(isinstance(required, list) and all(has_text(item) for item in required),
            "required_tests には検証項目 ID の配列を指定してください。")
    require(len(required) == len(set(required)), "required_tests に重複があります。")
    require(isinstance(tests, dict), "tests には検証項目のオブジェクトを指定してください。")
    required_ids = REQUIRED.union(required)
    failed = []
    blocked = []
    for name, check in tests.items():
        require(has_text(name) and isinstance(check, dict), "tests の項目形式が不正です。")
        state = check.get("status")
        require(state in RESULTS and has_text(check.get("evidence")),
                f"{name} に有効な status と evidence を指定してください。")
        kind = check.get("kind")
        require(kind in ("suite", "check") and (name not in REQUIRED or kind == "check"),
                f"{name} の kind が不正です。")
        if kind == "suite" and state == "PASS":
            count = check.get("executed")
            require(type(count) is int and count >= 0, f"{name} の実行件数が不正です。")
            if count == 0:
                blocked.append(name)
        if state == "FAIL":
            failed.append(name)
        if state == "BLOCKED" or state == "SKIPPED" and name in required_ids:
            blocked.append(name)
    blocked.extend(required_ids - tests.keys())
    return sorted(failed), sorted(set(blocked))


def check_fields(candidate):
    fields = candidate.get("version_fields")
    require(isinstance(fields, dict) and all(has_text(name) and has_text(value)
                                             for name, value in fields.items()),
            "version_fields に実測したバージョン表記を指定してください。")
    require(has_text(candidate.get("version")) and "plugin_header" in fields,
            "候補の version と plugin_header を指定してください。")
    return all(value == candidate["version"] for value in fields.values())


def duplicate_state(record, candidate, release):
    prior = release.get("prior")
    if prior is None:
        return None
    require(isinstance(prior, dict) and prior.get("state") in ("published", "pending", "failed"),
            "prior の公開状態が不正です。")
    identity = {key: record[key] for key in ("repository", "plugin", "target_wp")}
    identity.update({key: candidate.get(key) for key in ("commit", "artifact_sha256")})
    if not all(key in prior and prior[key] == value for key, value in identity.items()):
        return None
    require(has_text(prior.get("evidence")), "再実行の判断根拠を prior.evidence に記録してください。")
    if prior["state"] == "published":
        return result("NO_CHANGE", "同じ成果物の検証と公開を確認済みです。")
    if prior["state"] == "pending":
        return result("RELEASE_PENDING", "同じ候補の公開を確認中です。")
    return result("FAILED", "同じ候補の公開が失敗しました。既存の公開処理を確認してください。")


def validate(record):
    require(isinstance(record, dict), "検証記録は JSON オブジェクトで指定してください。")
    mode, phase = record.get("mode"), record.get("phase")
    require(mode in MODES and phase in ("verify", "ready", "final"), "mode または phase が不正です。")
    require(mode != "CHECK" or phase == "verify", "CHECK では verify を使用してください。")
    require(mode == "MAINTAIN" or phase != "final", "final は MAINTAIN 専用です。")
    require(all(has_text(record.get(key)) for key in ("repository", "plugin"))
            and is_commit(record.get("start_commit")), "対象と開始コミットを指定してください。")
    failed, blocked = check_tests(record.get("required_tests"), record.get("tests"))
    target, actual = record.get("target_wp"), record.get("actual_wp")
    require(is_wp_version(target), "target_wp に正しい WordPress バージョンを指定してください。")
    require(actual is None or is_wp_version(actual), "actual_wp に実測値または null を指定してください。")
    escalation = record.get("escalation")
    if escalation is not None:
        require(isinstance(escalation, dict) and isinstance(escalation.get("reason"), str)
                and escalation["reason"] in ESCALATIONS and has_text(escalation.get("evidence")),
                "escalation の理由コードと根拠を指定してください。")
        return result("ESCALATION_REQUIRED", escalation["evidence"])
    if target != actual or not has_text(record.get("runtime_evidence")):
        return result("BLOCKED", "対象 WordPress と実行環境の一致を確認できません。")
    if failed:
        return result("FAILED", "失敗した検証項目: " + ", ".join(failed))
    if blocked:
        return result("BLOCKED", "未完了の検証項目: " + ", ".join(blocked))
    if mode == "CHECK":
        return result("CHECKED", "必須検証が完了しました。")
    unchanged = record.get("no_change_evidence")
    if unchanged is not None:
        require(phase == "verify" and has_text(unchanged), "変更不要の根拠は verify に記録してください。")
        return result("NO_CHANGE", unchanged)
    if phase == "verify":
        return result("VERIFIED", "必須検証が完了しました。更新が必要なら版を同期して候補を検証してください。")

    candidate = record.get("candidate")
    require(isinstance(candidate, dict), "candidate を指定してください。")
    if not check_fields(candidate):
        return result("FAILED", "候補のバージョン表記が一致しません。")
    require(is_commit(candidate.get("revision")), "候補の Git ツリー ID を指定してください。")
    if candidate["revision"] != record.get("tested_revision"):
        return result("BLOCKED", "検証したツリーと候補のツリーが一致しません。")
    package_state = candidate.get("package")
    require(package_state in RESULTS and has_text(candidate.get("package_evidence")),
            "候補の配布物の状態と根拠を指定してください。")
    if package_state == "FAIL":
        return result("FAILED", "配布物の検証に失敗しました。")
    require(type(candidate.get("package_required")) is bool, "package_required を指定してください。")
    if package_state == "BLOCKED" or package_state == "SKIPPED" and candidate["package_required"]:
        return result("BLOCKED", "必要な配布物を確認できません。")
    if package_state == "PASS":
        require(is_digest(candidate.get("artifact_sha256")), "配布物の SHA-256 を指定してください。")
    else:
        require(candidate.get("artifact_sha256") is None, "配布物がない場合、ハッシュは null にしてください。")
    if mode == "PREPARE":
        return result("PREPARED", "候補のバージョンと必要な配布物を確認しました。")

    release = record.get("release")
    require(isinstance(release, dict), "release を指定してください。")
    method = release.get("method")
    require(method in ("existing", "none", "unknown"), "release.method が不正です。")
    if not is_commit(candidate.get("commit")) or not has_text(candidate.get("commit_evidence")):
        return result("BLOCKED", "検証したツリーに対応する公開対象コミットを確認してください。")
    if method == "unknown" or not has_text(release.get("method_evidence")):
        return result("BLOCKED", "既存の公開方式を特定できません。")
    if method == "none":
        require(phase == "ready", "公開機構がない場合は ready を使用してください。")
        return result("RELEASE_SKIPPED", "既存の公開機構がありません。")

    if phase == "final":
        outcome = release.get("outcome")
        require(outcome in ("published", "pending", "failed") and has_text(release.get("evidence")),
                "公開結果と照合根拠を指定してください。")
        if outcome == "published":
            require(has_text(release.get("url")), "公開先 URL を指定してください。")
            observed = release.get("observed")
            require(isinstance(observed, dict), "公開された版・コミット・配布物の実測値を指定してください。")
            if any(key not in observed or observed[key] != candidate.get(key)
                   for key in ("version", "commit", "artifact_sha256")):
                return result("FAILED", "公開された版、コミット、配布物が確認済みの候補と一致しません。")
        status = {"published": "SUCCESS", "pending": "RELEASE_PENDING", "failed": "FAILED"}
        return result(status[outcome], release["evidence"])

    previous = duplicate_state(record, candidate, release)
    if previous:
        return previous
    checks = release.get("preflight")
    require(isinstance(checks, dict), "release.preflight を指定してください。")
    for key in ("scope", "remote", "destination", "access"):
        if not has_text(checks.get(key)):
            return result("BLOCKED", f"公開前の {key} の確認根拠がありません。")
    if release.get("collision") != "clear" or not has_text(release.get("collision_evidence")):
        return result("BLOCKED", "タグ、リリース、既存の公開処理との衝突を解消してください。")
    require("previous_version" in record, "公開済みの previous_version を指定してください。")
    require(record["previous_version"] is None or has_text(record["previous_version"]),
            "previous_version は文字列または初回公開を示す null にしてください。")
    if record["previous_version"] == candidate["version"]:
        return result("BLOCKED", "公開済み版と同じ版の候補です。")
    return result("RELEASE_READY", "既存の公開手順を開始できる状態です。", can_publish=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="作業記録 JSON のパス")
    args = parser.parse_args()
    try:
        with open(args.record, encoding="utf-8") as stream:
            decision = validate(json.load(stream))
    except (OSError, ValueError) as error:
        print(json.dumps(result("BLOCKED", str(error)), ensure_ascii=False))
        return 2
    print(json.dumps(decision, ensure_ascii=False))
    return 1 if decision["status"] in ("BLOCKED", "FAILED", "ESCALATION_REQUIRED") else 0


if __name__ == "__main__":
    sys.exit(main())
