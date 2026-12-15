"""補助 CLI の入出力と対象への副作用を確認する。"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[2] / "wp-plugin-maintenance-setup"
SCORES = {
    "agents": 10, "features": 10, "development": 15, "wordpress": 10,
    "coverage": 20, "results": 10, "versioning": 5, "release": 10,
    "package": 5, "consistency": 5,
}
GATES = (
    "target", "main_features", "environment", "actual_wp", "reproducible_checks",
    "outcomes", "versioning", "release_conditions", "consistent_requirements",
)


class SetupTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "plugin"
        self.root.mkdir()

    def write(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def cli(self, script, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / f"{script}.py"), *map(str, args)],
            capture_output=True, text=True, timeout=10, check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def record(self, **fields):
        data = {
            "mode": "SETUP", "changed": True, "blocked": False,
            "scores": {key: {"points": value, "evidence": "評価用の根拠"} for key, value in SCORES.items()},
            "gates": {key: {"state": "met", "evidence": "評価用の根拠"} for key in GATES},
        }
        data.update(fields)
        return data

    def evaluate(self, record, *, status=0):
        path = self.base / "readiness.json"
        path.write_text(json.dumps(record), encoding="utf-8")
        return self.cli("validate_setup", "readiness", path, status=status)

    def test_inspection_accepts_requirements_only(self):
        self.write("README.md", "保存方法は未決定。")
        result = self.cli("inspect_project", self.root)
        self.assertEqual(result["plugins"], [])
        self.assertIn("README.md", result["files"]["documents"])
        self.assertEqual(list(self.root.iterdir()), [self.root / "README.md"])

    def test_inspection_finds_multiple_plugins_without_reading_generated_or_linked_php(self):
        for name in ("first/main.php", "second/main.php", "vendor/library/demo.php"):
            self.write(name, "<?php\n/**\n * Plugin Name: Example\n * Version: 0.1.0\n */")
        (self.root / "linked.php").symlink_to(self.root / "vendor/library/demo.php")
        self.write("first/tests/fixture.php", "<?php\n/* Plugin Name: Fixture */")
        result = self.cli("inspect_project", self.root)
        # モノレポの候補とバージョンを返し、自動で一つに決めない。
        self.assertEqual([item["path"] for item in result["plugins"]], ["first/main.php", "second/main.php"])
        self.assertEqual(result["plugins"][0]["header"]["Version"], "0.1.0")

    def test_inspection_lists_commands_without_running_or_printing_them(self):
        self.write("package.json", json.dumps({"scripts": {"test": "touch side-effect && echo FAKE_SECRET"}}))
        self.write("composer.json", "{")
        self.write("maintenance.json", "{")
        self.write(".github/workflows/release.yml", "name: publish")
        self.write(".wp-env.json", "{}")
        self.write(".env", "TOKEN=FAKE_SECRET")
        result = self.cli("inspect_project", self.root)
        self.assertEqual(result["scripts"], {"package.json": ["test"]})
        self.assertIn(".github/workflows/release.yml", result["files"]["workflows"])
        self.assertIn(".wp-env.json", result["files"]["environment"])
        self.assertTrue(any("composer.json" in item for item in result["warnings"]))
        self.assertTrue(any("maintenance.json" in item for item in result["warnings"]))
        self.assertNotIn("FAKE_SECRET", str(result))
        self.assertFalse((self.root / "side-effect").exists())

    def test_markdown_contract_accepts_cross_document_ids_without_configuration(self):
        self.write("AGENTS.md", "[保守](<docs/保守 資料.md#保守>)")
        self.write("docs/保守 資料.md", "| `F-001` | 設定保存 |\n")
        self.write("docs/testing.md", "| T-003 | F-001 | 保存して再読込する |\n")
        result = self.cli("validate_setup", "documents", self.root, "AGENTS.md", "docs/保守 資料.md", "docs/testing.md")
        self.assertEqual(result, {"errors": [], "ids": ["F-001", "T-003"]})
        self.assertFalse((self.root / "maintenance.json").exists())

    def test_markdown_rejects_missing_and_out_of_scope_links_and_conflicting_ids(self):
        self.write("docs/checks.md", "[対象外](../../outside.md)\n[欠落](missing.md)\n"
                    "| T-001 | F-009 | 確認 |\n| `T-001` | F-009 | 確認 |\n")
        (self.base / "outside.md").write_text("outside", encoding="utf-8")
        result = self.cli("validate_setup", "documents", self.root, "docs/checks.md", status=1)
        self.assertTrue(any("outside.md" in error for error in result["errors"]))
        self.assertTrue(any("missing.md" in error for error in result["errors"]))
        self.assertTrue(any("重複" in error for error in result["errors"]))
        self.assertTrue(any("未定義" in error for error in result["errors"]))

    def test_markdown_ignores_examples_and_is_repeatable(self):
        source = "~~~md\n[例](missing.md)\n| T-001 | F-099 | 例 |\n~~~\n`[例](other.md)`\n"
        path = self.write("docs/demo.md", source)
        arguments = ("validate_setup", "documents", self.root, "docs/demo.md")
        first = self.cli(*arguments)
        self.assertEqual(first, self.cli(*arguments))
        self.assertEqual(first["ids"], [])
        self.assertEqual(path.read_bytes(), source.encode())

    def test_readiness_normalizes_scores_and_needs_all_gates(self):
        data = self.record()
        data["scores"]["package"] = {"points": None, "evidence": "内部利用のみで梱包しない"}
        data["scores"]["release"]["points"] = 8
        data["gates"]["reproducible_checks"]["state"] = "unmet"
        result = self.evaluate(data)
        self.assertEqual((result["score"], result["earned"], result["possible"]), (98, 93, 95))
        self.assertEqual(result["status"], "PARTIAL")
        self.assertFalse(result["ready_equivalent"])

    def test_readiness_prioritizes_blocked_and_distinguishes_init_and_no_change(self):
        for fields, expected in [
            ({"mode": "INIT", "blocked": True}, "BLOCKED"),
            ({"mode": "SETUP", "blocked": True}, "BLOCKED"),
            ({"mode": "INIT"}, "PLANNED"),
            ({"mode": "REFRESH", "changed": False}, "NO_CHANGE"),
            ({"mode": "AUDIT", "changed": False}, "READY"),
        ]:
            with self.subTest(fields=fields):
                self.assertEqual(self.evaluate(self.record(**fields))["status"], expected)

    def test_readiness_rejects_malformed_inputs(self):
        for key, fields in [
            ("mode", {"mode": "RELEASE"}),
            ("changed", {"changed": "false"}),
            ("release_conditions", {"gates": {"release_conditions": None}}),
        ]:
            with self.subTest(key=key):
                self.assertTrue(self.evaluate(self.record(**fields), status=2))
        data = self.record()
        data["gates"]["actual_wp"] = {"state": "n/a", "evidence": "未実行"}
        self.assertIn("actual_wp", self.evaluate(data, status=2))


if __name__ == "__main__":
    unittest.main()
