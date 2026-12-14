"""Sheet 03: toolkit, plus the closing footer and the section rule.

TOOLKIT is the single source of truth for the toolkit sheet and its alt text.
Status is self-assessed: adjust it here as projects mature, then rebuild.
"""
from __future__ import annotations

from .common import REV, SHEET_COUNT, css, document, f, frame, mark, sheet_header, text, title_block

USE, DEV, NEXT = "use", "dev", "next"
TOOLKIT = [
    ("Data", [("Python", USE), ("SQL", USE), ("NumPy", USE), ("pandas", USE)]),
    ("ML & vision", [("PyTorch", DEV), ("OpenCV", DEV), ("YOLO", DEV)]),
    ("Backend", [("FastAPI", DEV), ("REST APIs", DEV), ("WebSocket", DEV), ("PostgreSQL", DEV)]),
    ("Engineering", [("Git", USE), ("GitHub", USE), ("pytest", DEV), ("Ruff", DEV), ("uv", DEV),
                     ("Docker", DEV), ("GitHub Actions", NEXT)]),
    ("Cloud & AI systems", [("Azure", NEXT), ("LLM APIs", NEXT), ("Agent frameworks", NEXT)]),
]
LEGEND = [(USE, "IN USE", "coursework and projects"),
          (DEV, "DEVELOPING", "through TickRadar and AERIS"),
          (NEXT, "NEXT", "planned project milestones")]


def _marker(x, y, status):
    s = 9
    if status == USE:
        return f'<rect class="ink" x="{f(x)}" y="{f(y)}" width="{s}" height="{s}"/>'
    if status == DEV:
        return (f'<rect class="si" x="{f(x + 0.5)}" y="{f(y + 0.5)}" width="{s - 1}" height="{s - 1}"/>'
                f'<rect class="ink" x="{f(x)}" y="{f(y)}" width="{s / 2}" height="{s}"/>')
    return (f'<rect class="ln2" stroke-dasharray="2 1.5" x="{f(x + 0.5)}" y="{f(y + 0.5)}" '
            f'width="{s - 1}" height="{s - 1}"/>')


def describe() -> str:
    names = {USE: "in use", DEV: "developing", NEXT: "next"}
    parts = []
    for status in (USE, DEV, NEXT):
        items = [n for _, group in TOOLKIT for n, s in group if s == status]
        parts.append(f"{names[status].capitalize()}: {', '.join(items)}.")
    return " ".join(parts)


def build(t: dict) -> str:
    rows = max(len(g) for _, g in TOOLKIT)
    H = 236 + (rows - 1) * 26 + 26 + 70
    b = frame(960, H)
    b += sheet_header(3, "TOOLKIT", "What I use, what I'm developing, what comes next",
                      "status reflects actual use, not aspiration", "SELF-ASSESSED", kind="REFERENCE", dot=False)
    for k, (status, label, sub) in enumerate(LEGEND):
        x = 40 + k * 296
        b.append(_marker(x, 147, status))
        b.append(text(x + 18, 155, label, "m f10 ink k"))
        b.append(text(x + 112, 155, sub, "s f11 mu"))
    b.append('<path class="ln" d="M40 174H920"/>')
    for c, (group, items) in enumerate(TOOLKIT):
        x = 40 + c * 176
        b.append(text(x, 202, f"{c + 1:02d}", "m f9 fa"))
        b.append(text(x + 22, 202, group.upper(), "m f9 ink k"))
        b.append(f'<path class="ln2" d="M{x} 212H{x + 160}"/>')
        for r, (name, status) in enumerate(items):
            y = 238 + r * 26
            delay = 0.25 + c * 0.1 + r * 0.04
            b.append(f'<g class="rise" style="animation-delay:{delay:.2f}s">' + _marker(x, y - 9, status)
                     + text(x + 18, y, name, "s f14 " + ("mu" if status == NEXT else "ink")) + "</g>")
    b += title_block(H - 70, [
        ("SHEET", "03 · Toolkit", 1.1, "ink"), ("BASIS", "self-assessment", 1.4, "ink"),
        ("UPDATED", "with each project milestone", 2.2, "ink"), ("REV", REV, 0.8, "ink"),
        ("DRAWN", "C. Deluca", 1.0, "ink"),
    ])
    title = "Toolkit — self-assessed, grouped by current use, active development and next milestones"
    return document(960, H, title, describe(), css(t), b)


def build_footer(t: dict) -> str:
    W, H = 960, 128
    b = frame(W, H)
    b.append(mark(40, 30, 52, spin=True))
    b.append(text(112, 54, "Christian Deluca", "s f22 ink"))
    b.append(text(112, 78, "COPENHAGEN, DENMARK · 55.6761° N 12.5683° E", "m f10 mu k"))
    b.append(text(920, 54, f"DRAWING SET · {SHEET_COUNT} SHEETS · REV {REV}", "m f10 mu k", "end"))
    b.append(text(920, 78, "ALL FIGURES CONCEPTUAL · GENERATED FROM CODE", "m f10 fa k", "end"))
    ticks = "".join(f"M{x} 104V{100 if x % 80 == 40 else 102}" for x in range(40, 921, 16))
    b.append(f'<path class="ln" d="M40 104H920{ticks}"/>')
    title = "Christian Deluca — Copenhagen, Denmark"
    desc = (f"Closing sheet with the CD monogram, name and location. Drawing set of {SHEET_COUNT} sheets; "
            "all figures on the profile are conceptual and generated from code.")
    return document(W, H, title, desc, css(t), b)


def build_rule(t: dict) -> str:
    W, H = 960, 20
    ticks = "".join(f"M{x} 10V{5 if x % 160 == 0 else 7}" for x in range(16, W, 16))
    body = [f'<path class="ln2" d="M0 10H{W}"/>', f'<path class="ln" d="{ticks}"/>',
            '<rect class="ink" x="0" y="7" width="6" height="6"/>']
    return document(W, H, "Section rule", "Thin divider with measurement ticks.", css(t), body)
