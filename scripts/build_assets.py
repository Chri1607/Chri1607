#!/usr/bin/env python3
"""Build the SVG assets.

    python scripts/build_assets.py

assets/banner-{dark,light}.svg         the profile banner (used by README.md)
assets/banner-mobile-{dark,light}.svg  compact layout for phones (same design, larger type)
assets/projects/<name>-<theme>.svg  TickRadar and AERIS sheets, kept for the future project READMEs

Standard library only. Output is deterministic. Edit the generators, never the SVGs.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import banner  # noqa: E402
from sheets import aeris, tickradar  # noqa: E402
from sheets.common import THEMES as SHEET_THEMES  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    print(f"{path.relative_to(ASSETS.parent)}  {path.stat().st_size / 1024:5.1f} KB")


def main() -> None:
    for theme, palette in banner.THEMES.items():
        write(ASSETS / f"banner-{theme}.svg", banner.build(palette))
        write(ASSETS / f"banner-mobile-{theme}.svg", banner.build(palette, "narrow"))
    for name, module in (("tickradar", tickradar), ("aeris", aeris)):
        for theme, palette in SHEET_THEMES.items():
            write(ASSETS / "projects" / f"{name}-{theme}.svg", module.build(palette))


if __name__ == "__main__":
    main()
