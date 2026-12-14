#!/usr/bin/env python3
"""Build every SVG in assets/ for both themes.

    python scripts/build_assets.py

Standard library only. Output is deterministic (seeded), so rebuilding produces
clean diffs. Edit content in scripts/sheets/*.py, never the generated SVGs.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sheets import aeris, hero, tickradar, toolkit  # noqa: E402
from sheets.common import THEMES  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets"
ASSETS = {
    "hero": hero.build,
    "tickradar": tickradar.build,
    "aeris": aeris.build,
    "toolkit": toolkit.build,
    "footer": toolkit.build_footer,
    "rule": toolkit.build_rule,
}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, build in ASSETS.items():
        for theme, palette in THEMES.items():
            path = OUT / f"{name}-{theme}.svg"
            path.write_text(build(palette), encoding="utf-8", newline="\n")
            print(f"{path.relative_to(OUT.parent)}  {path.stat().st_size / 1024:6.1f} KB")
    print("tickradar flags (index, z):", tickradar.flags_report())


if __name__ == "__main__":
    main()
