#!/usr/bin/env python3
"""Download the tech stack badges once and store them in assets/stack/.

    python scripts/fetch_stack_badges.py

Badges come from shields.io, with logos from Simple Icons (CC0). They are saved locally so
the README has no runtime dependency on any external service. Rerun only to add or change a
technology, then commit the SVGs. Badges that are no longer listed here are deleted.
"""
from __future__ import annotations

import base64
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "stack"
# AWS was dropped from current Simple Icons releases, so its logo comes from an older one.
AWS_LOGO = "https://cdn.jsdelivr.net/npm/simple-icons@5.20.0/icons/amazonaws.svg"

# file name, text on the badge, brand colour, Simple Icons slug (None: no logo, "aws": custom logo)
BADGES = [
    ("python", "Python", "3776AB", "python"),
    ("sql", "SQL", "4479A1", None),
    ("pytorch", "PyTorch", "EE4C2C", "pytorch"),
    ("opencv", "OpenCV", "5C3EE8", "opencv"),
    ("fastapi", "FastAPI", "009688", "fastapi"),
    ("postgresql", "PostgreSQL", "4169E1", "postgresql"),
    ("numpy", "NumPy", "4D77CF", "numpy"),
    ("pandas", "pandas", "150458", "pandas"),
    ("aws", "AWS", "E68A00", "aws"),
    ("docker", "Docker", "2496ED", "docker"),
    ("git", "Git", "F05032", "git"),
    ("github", "GitHub", "24292F", "github"),
    ("githubactions", "GitHub Actions", "2088FF", "githubactions"),
]


def fetch(url: str) -> bytes:
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.read()
    except urllib.error.URLError:  # Python builds without a CA bundle; curl uses the OS store
        return subprocess.run(["curl", "-sSf", "-m", "30", url], capture_output=True, check=True).stdout


def custom_logo(url: str) -> str:
    """A white version of a downloaded SVG logo, as a data URI for shields.io."""
    svg = fetch(url).decode("utf-8")
    svg = re.sub(r"<svg ", '<svg fill="#fff" ', svg, count=1)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    keep = set()
    for name, label, color, logo in BADGES:
        query = {"style": "for-the-badge"}
        if logo == "aws":
            query.update(logo=custom_logo(AWS_LOGO))
        elif logo:
            query.update(logo=logo, logoColor="white")
        url = f"https://img.shields.io/badge/{urllib.parse.quote(label)}-{color}?{urllib.parse.urlencode(query)}"
        data = fetch(url)
        if not data.lstrip().startswith(b"<svg"):
            raise SystemExit(f"{name}: unexpected response")
        (OUT / f"{name}.svg").write_bytes(data)
        keep.add(f"{name}.svg")
        print(f"assets/stack/{name}.svg  {len(data) / 1024:.1f} KB")
    for old in OUT.glob("*.svg"):
        if old.name not in keep:
            old.unlink()
            print(f"removed {old.name}")


if __name__ == "__main__":
    main()
