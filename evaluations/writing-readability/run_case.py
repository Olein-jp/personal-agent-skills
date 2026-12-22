"""Run one explicitly selected skill in a fresh temporary directory.

For controlled output comparison, not automatic skill-selection evaluation.
The invoking user must have a working Codex CLI and authorization/usage allowance.
No output is written to the original skills or Git history.
"""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "2c0689916f21b285e5ff2004a7eba1b2f55a185f"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=("before", "after"))
    parser.add_argument("case")
    parser.add_argument("--output", type=Path, required=True, help="fresh output directory")
    parser.add_argument("--model", default="gpt-6.2-sol")
    parser.add_argument("--effort", default="medium")
    args = parser.parse_args()
    cases = {x["id"]: x for x in json.loads((HERE / "cases/cases.json").read_text())}
    case = cases.get(args.case)
    if not case or case["skill"] not in {"olein-writing-style", "editorial-readability"}:
        parser.error("Use an individual W/R case or C02. C01 and C03 require separate workflow testing.")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    skill = case["skill"]
    with tempfile.TemporaryDirectory(prefix="writing-eval-") as directory:
        workspace = Path(directory)
        if args.version == "before":
            files = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASE, "--", skill], cwd=ROOT, text=True).splitlines()
            for name in files:
                target = workspace / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(subprocess.check_output(["git", "show", f"{BASE}:{name}"], cwd=ROOT))
        else:
            shutil.copytree(ROOT / skill, workspace / skill, ignore=shutil.ignore_patterns(".DS_Store"))
        prompt = (
            f"この作業ディレクトリ内の {skill}/SKILL.md を読み、その同じディレクトリの参照資料だけを使用し、"
            "以下の依頼に回答してください。同名の別の場所にあるスキルは使用しないでください。"
            "ファイル変更・外部調査・公開は行わないでください。\n" + case["request"]
        )
        # Criteria and version label are not passed to the generator.
        command = ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only",
                   "--json", "-m", args.model, "-c", f"model_reasoning_effort={args.effort}",
                   "-o", str(output / "output.md"), "-"]
        (output / "prompt.txt").write_text(prompt)
        meta = {"case": args.case, "version": args.version, "base": BASE, "model": args.model,
                "effort": args.effort, "sandbox": "read-only", "command": command}
        with (output / "events.jsonl").open("w") as stdout, (output / "stderr.log").open("w") as stderr:
            try:
                result = subprocess.run(command, input=prompt, text=True, cwd=workspace,
                                        stdout=stdout, stderr=stderr, timeout=300)
                meta["exit_code"] = result.returncode
            except subprocess.TimeoutExpired:
                meta["exit_code"] = None
                meta["error"] = "timeout"
        (output / "conditions.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
        return meta["exit_code"] if meta["exit_code"] is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
