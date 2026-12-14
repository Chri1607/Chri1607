"""Shared drawing system: palette, type, lettering, frames and title blocks.

GitHub serves repository SVGs with `default-src 'none'; style-src 'unsafe-inline'`,
so assets may only use inline CSS, system fonts and self-contained geometry.
"""
from __future__ import annotations

import re
from xml.sax.saxutils import escape

REV = "2026.12"
SHEET_COUNT = 3

THEMES = {
    "dark": {
        "bg": "#0B0E13", "panel": "#0F131A", "line": "#232A35", "line2": "#3A4350",
        "ink": "#ECE9E2", "mute": "#959CA7", "faint": "#5E6672",
        "acc": "#FF5C1F", "sig": "#9CC6E6",
    },
    "light": {
        "bg": "#F7F5F0", "panel": "#EFECE5", "line": "#DCD7CC", "line2": "#BAB3A6",
        "ink": "#15181D", "mute": "#565C66", "faint": "#878C94",
        "acc": "#B83C0A", "sig": "#285A86",
    },
}

SANS = "ui-sans-serif,-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

BASE_CSS = """
.bg{fill:$bg}.pn{fill:$panel}.bgt{fill:$bg}
.ln{fill:none;stroke:$line;stroke-width:1}.ln2{fill:none;stroke:$line2;stroke-width:1}
.si{fill:none;stroke:$ink}.ss{fill:none;stroke:$sig}.sa{fill:none;stroke:$acc}
.ink{fill:$ink}.mu{fill:$mute}.fa{fill:$faint}.ac{fill:$acc}.sg{fill:$sig}
.m{font-family:MONO}.s{font-family:SANS}.k{letter-spacing:.14em}
.f8{font-size:8.5px}.f9{font-size:9.5px}.f10{font-size:10.5px}.f11{font-size:11.5px}
.f12{font-size:12.5px}.f14{font-size:14px}.f18{font-size:18px}.f22{font-size:22px}
.glyph{fill:none;stroke:$ink;stroke-linejoin:miter;stroke-miterlimit:8}
.draw{animation:draw 1.2s cubic-bezier(.65,0,.25,1) both}
@keyframes draw{from{stroke-dasharray:1 1;stroke-dashoffset:1}to{stroke-dasharray:1 1;stroke-dashoffset:0}}
.rise{animation:rise .9s ease-out both}
@keyframes rise{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}
.pulse{animation:pulse 3.2s ease-out infinite;transform-origin:0 0}
@keyframes pulse{0%{transform:scale(1);opacity:.9}70%,100%{transform:scale(3);opacity:0}}
.spin{animation:spin 28s linear infinite;transform-origin:0 0}
@keyframes spin{to{transform:rotate(360deg)}}
"""
# Static fallback: every animated element's un-animated state is the finished drawing.
REDUCED_MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def css(theme: dict, extra: str = "") -> str:
    out = BASE_CSS.replace("MONO", MONO).replace("SANS", SANS) + extra
    for key in sorted(theme, key=len, reverse=True):
        out = out.replace("$" + key, theme[key])
    return out + REDUCED_MOTION


def f(v: float) -> str:
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s == "-0" else s


def text(x, y, s, cls, anchor=None, style=None) -> str:
    a = f' text-anchor="{anchor}"' if anchor else ""
    st = f' style="{style}"' if style else ""
    return f'<text x="{f(x)}" y="{f(y)}" class="{cls}"{a}{st}>{escape(s)}</text>'


def document(w, h, title, desc, style, body) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{escape(title)}</title>\n<desc id="desc">{escape(desc)}</desc>\n'
        f"<style>{style}</style>\n" + "\n".join(body) + "\n</svg>\n"
    )


def frame(w, h) -> list[str]:
    """Sheet border with drawing-zone ticks, like the margin of a technical drawing."""
    ticks = []
    for x in range(40, w - 39, 40):
        ticks.append(f"M{x} 1V6M{x} {h - 1}V{h - 6}")
    for y in range(40, h - 39, 40):
        ticks.append(f"M1 {y}H6M{w - 1} {y}H{w - 6}")
    return [
        f'<rect class="bg" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8"/>',
        f'<rect class="ln" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8"/>',
        f'<path class="ln" d="{"".join(ticks)}"/>',
    ]


# Monoline lettering on a 100-unit cap height. Rounded-square geometry keeps
# C, D, O, S, U and A in one family; the name is drawn, not typeset.
GLYPHS = {
    "A": (64, "M0 100 V32 A32 32 0 0 1 64 32 V100 M0 62 H64"),
    "C": (64, "M64 0 H32 A32 32 0 0 0 0 32 V68 A32 32 0 0 0 32 100 H64"),
    "D": (64, "M0 0 V100 H32 A32 32 0 0 0 64 68 V32 A32 32 0 0 0 32 0 Z"),
    "E": (60, "M60 0 H0 V100 H60 M0 50 H48"),
    "H": (64, "M0 0 V100 M64 0 V100 M0 50 H64"),
    "I": (0, "M0 0 V100"),
    "K": (64, "M0 0 V100 M60 0 L0 60 M22 38 L64 100"),
    "L": (56, "M0 0 V100 H56"),
    "N": (64, "M0 100 V0 L64 100 V0"),
    "O": (64, "M32 0 A32 32 0 0 0 0 32 V68 A32 32 0 0 0 32 100 A32 32 0 0 0 64 68 V32 A32 32 0 0 0 32 0 Z"),
    "R": (64, "M0 100 V0 H36 A25 25 0 0 1 36 50 H0 M34 50 L64 100"),
    "S": (64, "M64 0 H25 A25 25 0 0 0 25 50 H39 A25 25 0 0 1 39 100 H0"),
    "T": (64, "M0 0 H64 M32 0 V100"),
    "U": (64, "M0 0 V68 A32 32 0 0 0 64 68 V0"),
    " ": (36, ""),
}
GAP = 22
_TOKEN = re.compile(r"[MLHVAZ]|-?\d*\.?\d+")


def _place(d: str, ox: float, oy: float, k: float) -> str:
    toks, out, i, cmd = _TOKEN.findall(d), [], 0, ""
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            out.append(t)
            i += 1
            continue
        if cmd in "ML":
            out += [f(ox + float(toks[i]) * k), f(oy + float(toks[i + 1]) * k)]
            i += 2
        elif cmd == "H":
            out.append(f(ox + float(t) * k))
            i += 1
        elif cmd == "V":
            out.append(f(oy + float(t) * k))
            i += 1
        elif cmd == "A":
            rx, ry, rot, laf, sf, x, y = toks[i:i + 7]
            out += [f(float(rx) * k), f(float(ry) * k), rot, laf, sf,
                    f(ox + float(x) * k), f(oy + float(y) * k)]
            i += 7
    return " ".join(out)


def measure(s: str) -> float:
    return sum(GLYPHS[c][0] for c in s) + GAP * (len(s) - 1)


def lettering(s, x, y, cap, sw, delay=0.0, step=0.07, animate=True) -> list[str]:
    k, cx, out, n = cap / 100, x, [], 0
    for ch in s:
        w, d = GLYPHS[ch]
        if d:
            cls = "glyph draw" if animate else "glyph"
            st = f' style="animation-delay:{delay + n * step:.2f}s"' if animate else ""
            out.append(f'<path class="{cls}" d="{_place(d, cx, y, k)}" pathLength="1" stroke-width="{sw}"{st}/>')
            n += 1
        cx += (w + GAP) * k
    return out


def mark(x, y, size, spin=False) -> str:
    """Monogram: a D whose counter holds a rotating C, read as lens and radar sweep."""
    k = size / 64
    spin_cls = "spin si" if spin else "si"
    return (
        f'<g transform="translate({f(x)} {f(y)}) scale({k:.4f})">'
        f'<path class="si" stroke-width="{f(max(1.3, 3.2 * k) / k)}" d="M14 8V56H32A24 24 0 0 0 56 32A24 24 0 0 0 32 8Z"/>'
        f'<g transform="translate(33 32)"><path class="{spin_cls}" stroke-width="{f(max(1.1, 2.4 * k) / k)}" '
        f'd="M8.4 -7.1A11 11 0 1 0 8.4 7.1"/></g>'
        f'<circle class="ac" cx="33" cy="32" r="2.8"/></g>'
    )


def beacon(x, y, r=3.0, delay=0.0) -> str:
    return (
        f'<g transform="translate({f(x)} {f(y)})">'
        f'<circle r="{r}" class="pulse sa" vector-effect="non-scaling-stroke" style="animation-delay:{delay}s"/>'
        f'<circle r="{r}" class="ac"/></g>'
    )


def sheet_header(index, title, subtitle, note, status, kind="PERSONAL PROJECT", dot=True) -> list[str]:
    b = [text(40, 40, f"SHEET {index:02d} / {SHEET_COUNT:02d} · {kind}", "m f10 mu k")]
    if dot:
        b.append(beacon(778, 36.5, 3))
    b.append(text(790, 40, status, "m f10 ink k"))
    b += lettering(title, 40, 60, 40, 2.4, delay=0.1, step=0.06)
    sx = 40 + measure(title) * 0.4 + 30
    b.append(text(sx, 82, subtitle, "s f18 ink"))
    b.append(text(sx, 102, note, "m f10 mu"))
    b.append('<path class="ln" d="M40 122H920"/>')
    return b


def title_block(y, cells) -> list[str]:
    """Engineering title block. cells: (label, value, weight, value_class)."""
    total = sum(c[2] for c in cells)
    b = [f'<rect class="ln" x="40.5" y="{y + 0.5}" width="879" height="50"/>']
    x = 40.0
    for i, (label, value, weight, vcls) in enumerate(cells):
        if i:
            b.append(f'<path class="ln" d="M{f(x)} {y}V{y + 50}"/>')
        b.append(text(x + 12, y + 18, label, "m f8 fa k"))
        b.append(text(x + 12, y + 37, value, f"m f10 {vcls}"))
        x += 880 * weight / total
    return b
