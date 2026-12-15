#!/usr/bin/env python3
"""指定資料の参照、または一時評価記録の集計を読み取り専用で検証する。"""
import argparse
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(\s*(<[^>\n]+>|[^\s)]+)(?:\s+\"[^\"]*\")?\s*\)")
ROW = re.compile(r"^\|\s*`?([FT]-[0-9]{3,})`?\s*\|\s*([^|]*)\|")
FEATURE = re.compile(r"\bF-[0-9]{3,}\b")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")

WEIGHTS = {
    "agents": 10, "features": 10, "development": 15, "wordpress": 10,
    "coverage": 20, "results": 10, "versioning": 5, "release": 10,
    "package": 5, "consistency": 5,
}
GATES = (
    "target", "main_features", "environment", "actual_wp", "reproducible_checks",
    "outcomes", "versioning", "release_conditions", "consistent_requirements",
)


def validate_documents(root, paths):
    errors = []
    ids = {}
    references = []
    for relative in dict.fromkeys(paths):
        try:
            path = (root / relative).resolve()
            if Path(relative).is_absolute() or not path.is_relative_to(root):
                raise ValueError("escapes root")
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, ValueError, RuntimeError):
            errors.append(f"{relative}: 対象内の資料を読み取れません")
            continue
        fence = None
        for line_no, line in enumerate(lines, 1):
            marker = FENCE.match(line)
            if fence:
                if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not line[marker.end():].strip():
                    fence = None
                continue
            if marker:
                fence = marker[1]
                continue
            location = f"{relative}:{line_no}"
            # インラインコード中のリンク表記は例として扱う。
            markup = re.sub(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", "", line)
            for match in LINK.finditer(markup):
                try:
                    url = urlsplit(match[1].strip("<>"))
                    if url.scheme or url.netloc or not url.path:
                        continue
                    target = (path.parent / unquote(url.path)).resolve()
                    if not target.is_relative_to(root) or not target.exists():
                        errors.append(f"{location}: リンク先が対象内に存在しません: {url.path}")
                except (OSError, ValueError, RuntimeError):
                    errors.append(f"{location}: リンクを解決できません")
            row = ROW.match(line)
            if row:
                identifier, feature_field = row.groups()
                if identifier in ids:
                    errors.append(f"{location}: ID {identifier} が {ids[identifier]} と重複しています")
                ids.setdefault(identifier, location)
                if identifier.startswith("T-"):
                    linked = FEATURE.findall(feature_field)
                    if not linked:
                        errors.append(f"{location}: {identifier} の対応機能 ID がありません")
                    references.extend((feature_id, location) for feature_id in linked)
    for identifier, location in references:
        if identifier not in ids:
            errors.append(f"{location}: 未定義の機能 ID {identifier}")
    return {"errors": errors, "ids": sorted(ids)}


def assess(record):
    if not isinstance(record, dict):
        raise ValueError("評価記録はオブジェクトにしてください")
    mode = record.get("mode")
    if mode not in ("INIT", "SETUP", "AUDIT", "ENHANCE", "REFRESH"):
        raise ValueError("mode が不正です")
    if type(record.get("changed")) is not bool or type(record.get("blocked")) is not bool:
        raise ValueError("changed と blocked は真偽値で指定してください")

    scores = record.get("scores")
    if not isinstance(scores, dict) or scores.keys() != WEIGHTS.keys():
        raise ValueError("scores には全評価項目が必要です")
    earned = possible = 0
    for key, maximum in WEIGHTS.items():
        item = scores[key]
        if not valid_evidence(item) or "points" not in item:
            raise ValueError(f"scores.{key}: points と根拠を記入してください")
        points = item["points"]
        if points is None:
            continue
        if type(points) is not int or not 0 <= points <= maximum:
            raise ValueError(f"scores.{key}: 0〜{maximum} または null")
        earned += points
        possible += maximum

    gates = record.get("gates")
    if not isinstance(gates, dict) or gates.keys() != set(GATES):
        raise ValueError("gates には全必須条件が必要です")
    unmet = []
    for key in GATES:
        item = gates[key]
        allowed = ("met", "unmet", "unknown", "n/a") if key == "release_conditions" else ("met", "unmet", "unknown")
        if not valid_evidence(item) or item.get("state") not in allowed:
            raise ValueError(f"gates.{key}: 有効な state と根拠が必要です")
        if item["state"] in ("unmet", "unknown"):
            unmet.append(key)

    ready = not unmet and not record["blocked"] and mode != "INIT"
    if record["blocked"]:
        status = "BLOCKED"
    elif mode == "INIT":
        status = "PLANNED"
    elif ready and not record["changed"] and mode in ("SETUP", "REFRESH", "ENHANCE"):
        status = "NO_CHANGE"
    else:
        status = "READY" if ready else "PARTIAL"
    score = int((Decimal(earned * 100) / possible).quantize(Decimal("1"), ROUND_HALF_UP)) if possible else None
    return {"score": score, "earned": earned, "possible": possible, "unmet_gates": unmet,
            "ready_equivalent": ready, "status": status}


def valid_evidence(item):
    return isinstance(item, dict) and isinstance(item.get("evidence"), str) and bool(item["evidence"].strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    documents = commands.add_parser("documents", help="指定の資料の相対リンクと機能・テスト表を検査")
    documents.add_argument("root", type=Path)
    documents.add_argument("paths", nargs="+")
    readiness = commands.add_parser("readiness", help="一時 JSON 記録のスコアと必須条件を集計")
    readiness.add_argument("record", type=Path)
    args = parser.parse_args()

    try:
        if args.command == "documents":
            if not args.root.is_dir():
                raise ValueError("対象のディレクトリが存在しません")
            result = validate_documents(args.root.resolve(), args.paths)
        else:
            result = assess(json.loads(args.record.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result.get("errors") else 0


if __name__ == "__main__":
    raise SystemExit(main())
