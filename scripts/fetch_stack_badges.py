#!/usr/bin/env python3
"""Download the tech stack badges once and store them in assets/stack/.

    python scripts/fetch_stack_badges.py

Badges come from shields.io (logos from Simple Icons, CC0). They are saved locally
so the README has no runtime dependency on any external service. Rerun only to
add a technology or to change the colour, then commit the SVGs.
"""
from __future__ import annotations

import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "stack"
COLOR = "1B2540"
# file name, text on the badge, Simple Icons slug (None when no good logo exists)
BADGES = [
    ("python", "Python", "python"), ("sql", "SQL", None), ("numpy", "NumPy", "numpy"), ("pandas", "pandas", "pandas"),
    ("pytorch", "PyTorch", "pytorch"), ("opencv", "OpenCV", "opencv"), ("yolo", "YOLO", None),
    ("fastapi", "FastAPI", "fastapi"), ("postgresql", "PostgreSQL", "postgresql"), ("docker", "Docker", "docker"),
    ("git", "Git", "git"), ("github", "GitHub", "github"), ("pytest", "pytest", "pytest"),
    ("ruff", "Ruff", "ruff"), ("uv", "uv", "uv"),
]


def fetch(url: str) -> bytes:
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.read()
    except urllib.error.URLError:  # Python builds without a CA bundle; curl uses the OS store
        return subprocess.run(["curl", "-sSf", "-m", "30", url], capture_output=True, check=True).stdout


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, label, logo in BADGES:
        query = {"style": "flat-square"}
        if logo:
            query.update(logo=logo, logoColor="white")
        url = f"https://img.shields.io/badge/{urllib.parse.quote(label)}-{COLOR}?{urllib.parse.urlencode(query)}"
        data = fetch(url)
        if not data.lstrip().startswith(b"<svg"):
            raise SystemExit(f"{name}: unexpected response")
        (OUT / f"{name}.svg").write_bytes(data)
        print(f"assets/stack/{name}.svg  {len(data) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
