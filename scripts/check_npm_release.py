#!/usr/bin/env python3
"""Fail when npm `aigent-hive` latest stable has no content/releases/<version>.json.

Run daily by .github/workflows/release-content.yml. It only reports a missing content file;
it never blocks a build or a deploy. The site keeps showing the highest version that has one.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = "https://registry.npmjs.org/aigent-hive"


def main() -> int:
    with urllib.request.urlopen(REGISTRY, timeout=30) as resp:
        latest = json.load(resp)["dist-tags"]["latest"]
    path = ROOT / "content" / "releases" / f"{latest}.json"
    if path.is_file():
        print(f"ok: npm latest {latest} has {path.relative_to(ROOT).as_posix()}")
        return 0
    print(
        f"::error::npm latest is {latest} but content/releases/{latest}.json is missing. "
        "Add the release content (What's new, comparison scenes, affected sections) so the site shows it.",
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
