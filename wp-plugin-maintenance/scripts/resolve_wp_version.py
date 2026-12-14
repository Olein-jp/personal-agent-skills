#!/usr/bin/env python3
"""WordPress.org の一般配布向け応答から最新安定版を取得する。"""

import datetime
import json
import re
import sys
from urllib.request import Request, urlopen

SOURCE = "https://api.wordpress.org/core/version-check/1.7/"
STABLE = re.compile(r"[1-9][0-9]*\.(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*))?")
PRERELEASE = re.compile(
    r"(?i)[1-9][0-9]*\.[0-9]+(?:\.[0-9]+)?[-.]?(?:alpha|beta|rc|nightly|dev)"
    r"(?:[-.]?[0-9a-z]+)*"
)


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def select_stable(payload):
    offers = payload.get("offers") if isinstance(payload, dict) else None
    if not isinstance(offers, list):
        raise ValueError("公式 API の offers が配列ではありません。")
    upgrades = set()
    stable = set()
    for offer in offers:
        if not isinstance(offer, dict):
            raise ValueError("公式 API の offers に不正な項目があります。")
        response = offer.get("response")
        if response not in ("upgrade", "autoupdate"):
            continue
        current = offer.get("current")
        if not isinstance(current, str) or offer.get("version", current) != current:
            raise ValueError("公式 API の current と version を確認できません。")
        if PRERELEASE.fullmatch(current):
            continue
        if not STABLE.fullmatch(current):
            raise ValueError(f"公式 API のバージョン表記が不明です（{current}）。")
        stable.add(current)
        if response == "upgrade":
            upgrades.add(current)
    if len(upgrades) != 1:
        raise ValueError("公式 API の候補から最新安定版を一意に特定できません。")
    latest = upgrades.pop()
    if latest != max(stable, key=version_key):
        raise ValueError("公式 API の安定版候補が推奨アップグレード版と一致しません。")
    return latest


def fetch_payload():
    request = Request(SOURCE, headers={"Accept": "application/json", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=15) as response:
        if response.geturl() != SOURCE:
            raise ValueError("公式 API が別の URL へリダイレクトしました。")
        raw = response.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("公式 API の応答が上限を超えています。")
    return json.loads(raw)


def main():
    try:
        version = select_stable(fetch_payload())
    except (OSError, ValueError) as error:
        print(f"最新安定版の取得に失敗しました（{error}）。", file=sys.stderr)
        return 1
    print(json.dumps({
        "version": version,
        "retrieved_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "source": SOURCE,
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
