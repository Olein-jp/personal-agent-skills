"""Static regression checks; not evaluation of generated Japanese prose."""
import json
import os
import sys
import tempfile
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NAMES = ("olein-writing-style", "editorial-readability")
BASE = "2c0689916f21b285e5ff2004a7eba1b2f55a185f"


def read(name, path="SKILL.md"):
    return (ROOT / name / path).read_text()


class SkillContract(unittest.TestCase):
    def test_frontmatter_shape(self):
        # These two skills deliberately use only single-line plain YAML fields.
        # This verifies that subset; a full YAML parser is a separate check.
        for name in NAMES:
            with self.subTest(name=name):
                match = re.match(r"^---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n", read(name))
                self.assertIsNotNone(match)
                self.assertEqual(match.group(1), name)
                description = match.group(2)
                self.assertTrue(0 < len(description) <= 1024)
                self.assertNotRegex(description, r"[<>]|:\s|\s#")
                self.assertIn("既存", description)
                self.assertIn("公開前QA", description)

    def test_references_exist_and_reachable(self):
        for name in NAMES:
            folder = ROOT / name
            body = read(name)
            refs = {p.relative_to(folder).as_posix() for p in (folder / "references").glob("*.md")}
            self.assertEqual(set(re.findall(r"\]\((references/[^)]+\.md)\)", body)), refs)
            for p in [folder / "SKILL.md", *(folder / "references").glob("*.md")]:
                for rel in re.findall(r"\]\(([^):#]+\.md)\)", p.read_text()):
                    with self.subTest(path=p, link=rel):
                        self.assertTrue((p.parent / rel).is_file())

    def test_common_priorities_match(self):
        sections = [read(name).split("## 共通優先順位\n", 1)[1].split("\n## ", 1)[0] for name in NAMES]
        self.assertEqual(*sections)

    def test_preserved_references(self):
        for name, path in [
            ("olein-writing-style", "references/source-sample.md"),
            ("olein-writing-style", "references/wordpress-ja-notation.md"),
            ("olein-writing-style", "references/visual-prompt-guidance.md"),
            ("editorial-readability", "references/ai-writing-patterns.md"),
            *((name, "agents/openai.yaml") for name in NAMES),
        ]:
            with self.subTest(name=name, path=path):
                old = subprocess.check_output(["git", "show", f"{BASE}:{name}/{path}"], cwd=ROOT)
                self.assertEqual((ROOT / name / path).read_bytes(), old)

    def test_writing_contract(self):
        body = read(NAMES[0])
        for marker in ("企画・構成のみ", "資料ありの執筆", "調査を伴う執筆", "指定箇所の改稿",
                       "一次・公式情報", "対象日・バージョン", "末尾", "[実体験を追記:",
                       "匿名化", "画像生成は明示依頼時のみ", "ココナラブログ", "無条件移行"):
            self.assertIn(marker, body)

    def test_readability_contract(self):
        body = read(NAMES[1])
        for marker in ("直接編集", "レビューのみ", "構成編集", "Preserve", "Diagnose",
                       "Edit", "Re-read", "Verify", "Redundancy", "Density", "Complexity",
                       "Predictability", "Specificity", "Variation", "Voice", "問題がなければ変更しない",
                       "ファイルは変更しない", "他の筆者", "無制限"):
            self.assertIn(marker, body)

    def test_case_manifest(self):
        cases = json.loads((HERE / "cases/cases.json").read_text())
        expected = {f"W{i:02}" for i in range(1, 9)} | {f"R{i:02}" for i in range(1, 9)} | {"C01", "C02", "C03"}
        self.assertEqual({c["id"] for c in cases}, expected)
        self.assertEqual(len(cases), len(expected))
        self.assertTrue(all(c["request"].strip() and c["expect"].strip() for c in cases))

    def test_runner_isolated_snapshots_with_stub(self):
        # Stub checks runner I/O and snapshot selection, not model behavior.
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            stub = temp / "codex"
            stub.write_text(
                "#!/usr/bin/env python3\n"
                "import pathlib, sys\n"
                "prompt = sys.stdin.read()\n"
                "assert 'olein-writing-style/SKILL.md' in prompt\n"
                "assert 'Web制作者向け' in prompt\n"
                "assert '既知概念の定義を省き' not in prompt\n"
                "out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1])\n"
                "out.write_bytes(pathlib.Path('olein-writing-style/SKILL.md').read_bytes())\n"
            )
            stub.chmod(0o755)
            env = dict(os.environ, PATH=str(temp) + os.pathsep + os.environ["PATH"])
            for side in ("before", "after"):
                dest = temp / side
                subprocess.run([sys.executable, str(HERE / "run_case.py"), side, "W02",
                                "--output", str(dest)], env=env, check=True)
                result = (dest / "output.md").read_bytes()
                expected = (subprocess.check_output(
                    ["git", "show", f"{BASE}:olein-writing-style/SKILL.md"], cwd=ROOT)
                    if side == "before" else (ROOT / "olein-writing-style/SKILL.md").read_bytes())
                self.assertEqual(result, expected)
                self.assertEqual(json.loads((dest / "conditions.json").read_text())["exit_code"], 0)

    def test_output_pairs_exist(self):
        # Illustrations only, not independently generated outputs.
        expected = {"W01", "W02", "R01", "R02"}
        for side in ("before", "after"):
            self.assertEqual({p.stem for p in (HERE / "outputs" / side).glob("*.md")}, expected)


if __name__ == "__main__":
    unittest.main()
