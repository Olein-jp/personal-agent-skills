"""WordPress Core の解決と公開判定の受け入れテスト。"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

SCRIPTS = Path(__file__).resolve().parents[2] / "wp-plugin-maintenance" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from resolve_wp_version import main as resolve_main, select_stable
from validate_maintenance import REQUIRED, validate


def offer(version, response="upgrade"):
    return {"current": version, "version": version, "response": response}


def manifest():
    commit = "a" * 40
    tree = "b" * 40
    return {
        "mode": "MAINTAIN",
        "phase": "ready",
        "repository": "local/plugin",
        "plugin": "fixture-plugin",
        "start_commit": "c" * 40,
        "target_wp": "7.2",
        "actual_wp": "7.2",
        "runtime_evidence": "wp core version: 7.2",
        "required_tests": ["php_unit"],
        "tests": {
            **{key: {"status": "PASS", "kind": "check", "evidence": "動作ログ"} for key in REQUIRED},
            "php_unit": {"status": "PASS", "kind": "suite", "executed": 12, "evidence": "12件通過"},
        },
        "previous_version": "1.2.3",
        "tested_revision": tree,
        "candidate": {
            "version": "1.2.4",
            "version_fields": {"plugin_header": "1.2.4", "stable_tag": "1.2.4", "zip": "1.2.4"},
            "commit": commit,
            "commit_evidence": "公開対象のツリーと検証対象を照合",
            "revision": tree,
            "package": "PASS",
            "package_required": True,
            "package_evidence": "パッケージ検査とインストールのログ",
            "artifact_sha256": "d" * 64,
        },
        "release": {
            "method": "existing",
            "method_evidence": "既存のタグ公開ワークフローと公開履歴を照合",
            "collision": "clear",
            "collision_evidence": "タグ・リリース・ジョブを照会",
            "preflight": {key: "確認済みの根拠" for key in ("scope", "remote", "destination", "access")},
        },
    }


class VersionTests(unittest.TestCase):
    def test_t01_latest_stable(self):
        self.assertEqual(select_stable({"offers": [offer("7.2")]}), "7.2")

    def test_t02_ignore_prereleases(self):
        versions = [offer(version) for version in ("7.3-beta2", "7.4-RC1", "8.0-nightly", "8.0-alpha-123")]
        self.assertEqual(select_stable({"offers": [*versions, offer("7.2")]}), "7.2")

    def test_t03_compare_series_numerically(self):
        self.assertEqual(select_stable({"offers": [
            offer("7.9.99", "autoupdate"), offer("7.10.2"), offer("7.10.1", "autoupdate")
        ]}), "7.10.2")

    def test_t04_stop_on_api_failure(self):
        api_errors = [
            TimeoutError(), URLError("DNS"), HTTPError("https://api.wordpress.org/", 503, "", {}, None),
            json.JSONDecodeError("invalid document", "", 0),
        ]
        for error in api_errors:
            with self.subTest(error=type(error)), patch("resolve_wp_version.fetch_payload", side_effect=error):
                with patch("sys.stdout") as stdout, patch("sys.stderr") as stderr:
                    self.assertEqual(resolve_main(), 1)
                    stdout.write.assert_not_called()
                    stderr.write.assert_called()

    def test_conflicting_offers_stop(self):
        for offers in ([offer("7.2"), offer("7.3")],
                       [offer("7.2"), offer("7.3", "autoupdate")],
                       [{"response": "upgrade", "version": "7.3", "current": "7.2"}],
                       [offer("7.2-unknown")], [offer("7.3-RC1")]):
            with self.subTest(offers=offers), self.assertRaises(ValueError):
                select_stable({"offers": offers})


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.data = manifest()

    def assert_status(self, expected, publish=False):
        decision = validate(self.data)
        self.assertEqual((decision["status"], decision["can_publish"]), (expected, publish), decision)

    def prior(self, state="published"):
        return {
            **{key: self.data[key] for key in ("repository", "plugin", "target_wp")},
            **{key: self.data["candidate"][key] for key in ("commit", "artifact_sha256")},
            "state": state,
            "evidence": "公開先と互換性記録を照合",
        }

    def test_t05_wrong_runtime(self):
        self.data["actual_wp"] = "7.1.9"
        self.assert_status("BLOCKED")

    def test_t06_all_pass(self):
        commit = self.data["candidate"].pop("commit")
        self.data["phase"] = "verify"
        self.assert_status("VERIFIED")
        self.data["phase"] = "ready"
        self.assert_status("BLOCKED")
        self.data["candidate"]["commit"] = commit
        self.assert_status("RELEASE_READY", publish=True)

    def test_t07_required_failure(self):
        self.data["tests"]["main_feature"]["status"] = "FAIL"
        self.assert_status("FAILED")

    def test_t08_no_runtime(self):
        self.data["actual_wp"] = None
        self.data["tests"] = {}
        self.assert_status("BLOCKED")

    def test_t09_no_release_mechanism(self):
        self.data["release"] = {"method": "none", "method_evidence": "公開手順と履歴が存在しない"}
        self.assert_status("RELEASE_SKIPPED")

    def test_t10_t17_cli_preserves_user_changes_in_check(self):
        self.data.update(mode="CHECK", phase="verify")
        with tempfile.TemporaryDirectory() as path:
            repo = Path(path)
            subprocess.run(["git", "init", "-q", path], check=True)
            marker = repo / "fixture.php"
            marker.write_text("<?php // 作業開始時の内容\n")
            subprocess.run(["git", "add", "fixture.php"], cwd=repo, check=True)
            marker.write_text("<?php // 利用者の編集\n")
            record = repo / "record.json"
            record.write_text(json.dumps(self.data))
            before = subprocess.check_output(["git", "status", "--porcelain"], cwd=repo)
            before_diff = subprocess.check_output(["git", "diff", "--"], cwd=repo)
            process = subprocess.run([sys.executable, str(SCRIPTS / "validate_maintenance.py"), str(record)],
                                     cwd=repo, check=True, capture_output=True, text=True)
            result = json.loads(process.stdout)
            self.assertEqual((result["status"], result["can_publish"]), ("CHECKED", False))
            self.assertEqual(subprocess.check_output(["git", "status", "--porcelain"], cwd=repo), before)
            self.assertEqual(subprocess.check_output(["git", "diff", "--"], cwd=repo), before_diff)
            self.assertEqual(marker.read_text(), "<?php // 利用者の編集\n")

    def test_t11_version_mismatch(self):
        self.data["candidate"]["version_fields"]["stable_tag"] = "1.2.3"
        self.assert_status("FAILED")

    def test_t12_no_new_release_if_changes_unnecessary(self):
        self.data.update(phase="verify", no_change_evidence="対象版の確認完了。公開済み版の変更不要")
        self.assert_status("NO_CHANGE")

    def test_t13_tag_collision_or_remote_unknown(self):
        for status in ("exists", "unknown"):
            with self.subTest(status=status):
                self.data["release"]["collision"] = status
                self.assert_status("BLOCKED")

    def test_t14_actions_failed(self):
        self.data.update(phase="final")
        self.data["release"].update(outcome="failed", evidence="公開ジョブが失敗")
        self.assert_status("FAILED")

    def test_t15_waiting_for_confirmation(self):
        self.data.update(phase="final")
        self.data["release"].update(outcome="pending", evidence="WordPress.org の承認待ち")
        self.assert_status("RELEASE_PENDING")
        self.data.update(phase="ready")
        self.data["release"]["prior"] = self.prior(state="pending")
        self.assert_status("RELEASE_PENDING")

    def test_t16_escalation(self):
        self.data["escalation"] = {"reason": "migration", "evidence": "保存データの移行が必要"}
        self.assert_status("ESCALATION_REQUIRED")

    def test_t18_prepared_is_never_publishable(self):
        self.data["mode"] = "PREPARE"
        del self.data["release"], self.data["candidate"]["commit"]
        self.assert_status("PREPARED")

    def test_t19_missing_or_broken_package(self):
        for state, expected in (("FAIL", "FAILED"), ("SKIPPED", "BLOCKED"), ("BLOCKED", "BLOCKED")):
            with self.subTest(state=state):
                self.data["candidate"]["package"] = state
                self.assert_status(expected)

    def test_t20_untested_main_feature(self):
        self.data["tests"]["main_feature"].update(status="SKIPPED", evidence="未確認")
        self.assert_status("BLOCKED")
        del self.data["tests"]["main_feature"]
        self.assert_status("BLOCKED")

    def test_t21_scope_or_candidate_unverified(self):
        del self.data["release"]["preflight"]["scope"]
        self.assert_status("BLOCKED")
        self.data["release"]["preflight"]["scope"] = "保守差分のみ"
        self.data["tested_revision"] = "e" * 40
        self.assert_status("BLOCKED")

    def test_t22_zero_executed(self):
        self.data["tests"]["php_unit"]["executed"] = 0
        self.assert_status("BLOCKED")

    def test_t23_post_release_exact_identity(self):
        self.data["release"]["prior"] = self.prior()
        self.data["release"]["collision"] = "exists"
        self.assert_status("NO_CHANGE")
        self.data["release"]["prior"]["artifact_sha256"] = "e" * 64
        self.assert_status("BLOCKED")

    def test_public_release_identity_must_match(self):
        self.data.update(phase="final")
        release = self.data["release"]
        candidate = self.data["candidate"]
        release.update(outcome="published", evidence="配布先の実物を検証",
                       url="https://example.org/releases/1.2.4",
                       prior=self.prior(state="pending"),
                       observed={key: candidate[key] for key in ("version", "commit", "artifact_sha256")})
        self.assert_status("SUCCESS")
        release["observed"]["version"] = "1.2.3"
        self.assert_status("FAILED")

    def test_same_version_cannot_start_a_new_release(self):
        self.data["previous_version"] = self.data["candidate"]["version"]
        self.assert_status("BLOCKED")


if __name__ == "__main__":
    unittest.main()
