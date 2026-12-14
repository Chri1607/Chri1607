#!/usr/bin/env python3
"""Static checks for the profile. Exits non-zero on any failure.

    python scripts/validate.py

Checks: SVG well-formedness and GitHub-safe content, theme pairs, size budget,
README references and alt text, honesty labels on illustrative sheets, and
that unpublished or excluded projects stay out of the README.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
NS = "{http://www.w3.org/2000/svg}"
MAX_KB = 64
# Each illustrative sheet must carry a visible disclaimer.
DISCLAIMERS = {"tickradar": "SYNTHETIC DATA", "aeris": "NOT MODEL OUTPUT"}
FORBIDDEN_IN_README = ["cyclesense", "rift", "lorem", "todo", "your-", "example.com"]

errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def check_svg(path: Path) -> None:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        fail(f"{path.name}: has a UTF-8 BOM")
    if len(raw) > MAX_KB * 1024:
        fail(f"{path.name}: {len(raw) / 1024:.1f} KB exceeds {MAX_KB} KB budget")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        fail(f"{path.name}: invalid XML ({exc})")
        return
    if root.tag != NS + "svg" or not root.get("viewBox"):
        fail(f"{path.name}: root must be <svg> with a viewBox")
    if root.find(NS + "title") is None or root.find(NS + "desc") is None:
        fail(f"{path.name}: missing <title>/<desc>")
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag in {"script", "foreignObject", "image", "iframe"}:
            fail(f"{path.name}: disallowed element <{tag}>")
        for attr, value in el.attrib.items():
            if attr.lower().startswith("on"):
                fail(f"{path.name}: event handler attribute {attr}")
            if "href" in attr and not value.startswith("#"):
                fail(f"{path.name}: external reference {value}")
    text = raw.decode("utf-8")
    if re.search(r"@import|@font-face|url\((?!#)", text):
        fail(f"{path.name}: external CSS resource (blocked by GitHub's CSP)")
    if "prefers-reduced-motion" not in text:
        fail(f"{path.name}: no reduced-motion fallback")
    stem = path.stem.rsplit("-", 1)[0]
    if stem in DISCLAIMERS and DISCLAIMERS[stem] not in text:
        fail(f"{path.name}: missing visible disclaimer '{DISCLAIMERS[stem]}'")


def check_readme() -> None:
    md = (ROOT / "README.md").read_text(encoding="utf-8")
    visible = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    for ref in re.findall(r'(?:src|srcset|href)="([^"]+)"', visible):
        if ref.startswith(("http://", "https://", "mailto:", "#")):
            fail(f"README: external link {ref} (verify it, then whitelist here)")
            continue
        if not (ROOT / ref).exists():
            fail(f"README: broken reference {ref}")
    for img in re.findall(r"<img\b[^>]*>", visible):
        alt = re.search(r'alt="([^"]*)"', img)
        if alt is None:
            fail(f"README: <img> without alt: {img[:60]}")
        elif not alt.group(1) and "rule-" not in img:
            fail(f"README: empty alt on non-decorative image: {img[:60]}")
    for pic in re.findall(r"<picture>.*?</picture>", visible, flags=re.S):
        if "prefers-color-scheme: dark" not in pic or "prefers-color-scheme: light" not in pic:
            fail("README: <picture> without both theme sources")
    lowered = visible.lower()
    for word in FORBIDDEN_IN_README:
        if re.search(rf"\b{re.escape(word)}", lowered):
            fail(f"README: contains '{word}' in visible content")
    sys.path.insert(0, str(ROOT / "scripts"))
    from sheets.toolkit import TOOLKIT  # noqa: E402

    alt = re.search(r'toolkit-light\.svg"[^>]*alt="([^"]*)"', visible)
    for _, items in TOOLKIT:
        for name, _status in items:
            if alt is None or name.lower() not in alt.group(1).lower():
                fail(f"README: toolkit alt text does not mention '{name}' (keep it in sync with TOOLKIT)")


def main() -> None:
    svgs = sorted(ASSETS.glob("*.svg"))
    if not svgs:
        fail("assets/: no SVGs, run scripts/build_assets.py")
    stems = {p.stem.rsplit("-", 1)[0] for p in svgs}
    for stem in stems:
        for theme in ("dark", "light"):
            if not (ASSETS / f"{stem}-{theme}.svg").exists():
                fail(f"assets/: missing {stem}-{theme}.svg")
    for path in svgs:
        check_svg(path)
    check_readme()
    for path in (ROOT / "scripts").rglob("*.py"):
        if path.read_bytes().startswith(b"\xef\xbb\xbf"):
            fail(f"{path.relative_to(ROOT)}: has a UTF-8 BOM")
    total = sum(p.stat().st_size for p in svgs) / 1024
    if errors:
        print("\n".join(f"FAIL  {e}" for e in errors))
        sys.exit(1)
    print(f"OK  {len(svgs)} SVGs ({total:.0f} KB total), README references, alt text and labels verified")


if __name__ == "__main__":
    main()
