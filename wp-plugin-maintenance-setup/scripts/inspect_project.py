#!/usr/bin/env python3
"""WordPress プラグインの候補と保守関連ファイルを読み取り専用で列挙する。"""
import argparse
import json
import os
import re
from pathlib import Path

SKIP_DIRS = {"node_modules", "vendor", "build", "dist", "coverage", "playwright-report", "test-results"}
HEADER_FIELDS = ("Plugin Name", "Version", "Requires at least", "Requires PHP", "Text Domain")


def plugin_header(path):
    with path.open("rb") as stream:
        header = stream.read(8192).decode("utf-8-sig", errors="replace")
    fields = {}
    for field in HEADER_FIELDS:
        match = re.search(rf"^[ \t/*#@]*{re.escape(field)}:[ \t]*([^\r\n]*)", header, re.I | re.M)
        if match:
            value = re.sub(r"\s*(?:\*/|\?>).*$", "", match[1]).strip()
            if value:
                fields[field] = value
    return fields if "Plugin Name" in fields else None


def manifest_scripts(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("scripts", {}), dict):
        raise ValueError("scripts はオブジェクトである必要があります")
    # コマンド定義は調査担当が直接確認する。引数等を棚卸し結果へ転記しない。
    return sorted(data.get("scripts", {}))


def classify(relative):
    name = relative.name.lower()
    if relative.parts[:2] == (".github", "workflows") and relative.suffix in {".yaml", ".yml"}:
        return "workflows"
    if name in {"agents.md", "agents.override.md", "readme.md", "readme.txt"}:
        return "documents"
    if relative.parts[0] == "docs" and relative.suffix.lower() in {".md", ".txt", ".rst"}:
        return "documents"
    if name in {"package.json", "composer.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
                "npm-shrinkwrap.json", "bun.lock", "bun.lockb", "composer.lock", ".gitignore",
                ".nvmrc", ".node-version", ".php-version"}:
        return "project_config"
    if name == "dockerfile" or name.startswith((".wp-env", "docker-compose", "compose.")):
        return "environment"
    if name.startswith(("phpunit", "phpcs", "phpstan", "playwright", "jest", "vitest", "cypress")):
        return "test_config"
    if {"tests", "test", "spec"}.intersection(relative.parts[:-1]) and relative.suffix in {".php", ".js", ".ts", ".mjs", ".cjs", ".tsx", ".jsx"}:
        return "tests"
    if relative.parts[0] == "scripts" or name in {"maintenance.json", ".distignore", "makefile"}:
        return "tooling"
    return None


def inspect(root):
    result = {"plugins": [], "scripts": {}, "files": {}, "warnings": []}

    def walk_error(error):
        result["warnings"].append(f"走査できません: {Path(error.filename).relative_to(root)}")

    for directory, children, files in os.walk(root, onerror=walk_error):
        children[:] = sorted(
            name for name in children if name not in SKIP_DIRS and (not name.startswith(".") or name == ".github")
        )
        for name in sorted(files):
            path = Path(directory) / name
            if path.is_symlink() or not path.is_file():
                continue
            relative = path.relative_to(root)
            group = classify(relative)
            if group:
                result["files"].setdefault(group, []).append(relative.as_posix())
            try:
                if path.suffix.lower() == ".php" and not {"tests", "test", "spec", "docs", "scripts"}.intersection(relative.parts[:-1]):
                    header = plugin_header(path)
                    if header:
                        result["plugins"].append({"path": relative.as_posix(), "header": header})
                if name in {"package.json", "composer.json"} and group == "project_config":
                    result["scripts"][relative.as_posix()] = manifest_scripts(path)
                if name == "maintenance.json":
                    json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                result["warnings"].append(f"読み取りまたは形式の確認が必要です: {relative.as_posix()}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("対象のディレクトリが存在しません")
    print(json.dumps(inspect(args.root.resolve()), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
