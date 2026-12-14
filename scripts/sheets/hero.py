"""Sheet 00: hero. Name plotted in monoline lettering above a signal -> structure -> system band."""
from __future__ import annotations

import math
import random

from .common import REV, css, document, f, frame, lettering, mark, measure, text

W, H = 960, 440
BAND_Y, BAND_H = 268, 136
ZONES = [40, 333.3, 626.7, 920]
CYCLE = 16.0
PARTICLES = 28
NODES = {
    "n1": (682, 336), "n2": (682, 378),
    "n3": (764, 320), "n4": (764, 356), "n5": (764, 392),
    "api": (852, 338), "alert": (852, 378),
}


def curve(x: float) -> float:
    u = (x - ZONES[1]) / (ZONES[2] - ZONES[1])
    return 356 + 15 * math.sin(u * 2 * math.pi - 0.6)


def _interp(stops, p):
    for (p0, x0, y0), (p1, x1, y1) in zip(stops, stops[1:]):
        if p0 <= p <= p1:
            u = 0 if p1 == p0 else (p - p0) / (p1 - p0)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return stops[-1][1], stops[-1][2]


def _particles(t: dict, rng: random.Random):
    styles, shapes = [], []
    entry = (ZONES[2], curve(ZONES[2]))
    for i in range(PARTICLES):
        base = rng.uniform(324, 390)
        stops = []
        for j, x in enumerate([44 + (ZONES[1] - 44) * q / 4 for q in range(5)]):
            y = min(394, max(320, base + rng.uniform(-16, 16)))
            stops.append((j * 7.5, x, y))
        residual = stops[-1][2] - curve(ZONES[1])
        for j in range(1, 9):
            x = ZONES[1] + (ZONES[2] - ZONES[1]) * j / 8
            stops.append((30 + 32 * j / 8, x, curve(x) + residual * max(0.0, 1 - j / 3) ** 2))
        hop1 = NODES[rng.choice(["n1", "n2"])]
        hop2 = NODES[rng.choice(["n3", "n4", "n5"])]
        alert = rng.random() < 0.2
        end = NODES["alert" if alert else "api"]
        stops += [(72, *hop1), (82, *hop2), (92, *end), (100, *end)]

        fills = {0: t["mute"], 28: t["mute"], 34: t["sig"], 62: t["sig"], 68: t["ink"]}
        if alert:
            fills.update({82: t["ink"], 86: t["acc"], 100: t["acc"]})
        else:
            fills[100] = t["ink"]
        opac = {0: 0, 4: 1, 90: 1, 97: 0, 100: 0}
        frames = {}
        for p, x, y in stops:
            frames.setdefault(p, {})["transform"] = f"translate({f(x)}px,{f(y)}px)"
        for p, v in fills.items():
            frames.setdefault(p, {})["fill"] = v
        for p, v in opac.items():
            frames.setdefault(p, {})["opacity"] = v
        body = "".join(
            f"{p:g}%{{" + ";".join(f"{k}:{v}" for k, v in props.items()) + "}"
            for p, props in sorted(frames.items())
        )
        delay = -CYCLE * i / PARTICLES
        styles.append(f"@keyframes p{i}{{{body}}}.p{i}{{animation:p{i} {CYCLE:g}s linear {delay:.2f}s infinite}}")

        # Static fallback: the particle frozen at its own phase of the cycle.
        phase = 100 * i / PARTICLES
        sx, sy = _interp(stops, phase)
        if phase < 31:
            fill = t["mute"]
        elif phase < 66:
            fill = t["sig"]
        else:
            fill = t["acc"] if alert and phase > 84 else t["ink"]
        op = min(1, phase / 4) if phase < 4 else max(0.0, 1 - (phase - 90) / 7) if phase > 90 else 1
        shapes.append(
            f'<circle class="p{i}" r="1.9" transform="translate({f(sx)} {f(sy)})" fill="{fill}" opacity="{op:.2f}"/>'
        )
    return styles, shapes, entry


def build(t: dict) -> str:
    rng = random.Random(1607)
    b = frame(W, H)

    b.append(mark(40, 21, 26))
    b.append(text(76, 38, "PROFILE · SHEET 00", "m f10 mu k"))
    b.append(text(480, 38, "COPENHAGEN, DENMARK · 55.6761° N 12.5683° E", "m f10 mu k", "middle"))
    b.append(text(920, 38, f"REV {REV}", "m f10 mu k", "end"))
    b.append('<path class="ln" d="M40 58H920"/>')

    name = "CHRISTIAN DELUCA"
    cap = 880 / measure(name) * 100
    top, base = 88, 88 + cap
    b.append(
        f'<path class="ln draw" pathLength="1" d="M40 {f(top)}H920M40 {f(top + cap / 2)}H920M40 {f(base)}H920"/>'
    )
    b.append(text(920, top - 6, "CAP", "m f8 fa k", "end"))
    b.append(text(920, base + 14, "BASELINE", "m f8 fa k", "end"))
    b += lettering(name, 40, top, cap, 3, delay=0.35, step=0.06)

    b.append(text(40, 216, "Applied AI and software engineering — from raw signal to running system.",
                  "s f22 ink rise", style="animation-delay:1.5s"))
    b.append(text(40, 244, "MSC HUMAN-CENTERED AI, DTU  /  STUDENT ASSISTANT, CBS  /  BSC AI & DATA ANALYTICS",
                  "m f10 mu k rise", style="animation-delay:1.7s;white-space:pre"))

    # Signal -> structure -> system band.
    b.append(f'<rect class="pn" x="40" y="{BAND_Y}" width="880" height="{BAND_H}"/>')
    b.append(f'<rect class="ln" x="40.5" y="{BAND_Y + 0.5}" width="879" height="{BAND_H - 1}"/>')
    labels = [("01  SIGNAL", "raw · noisy · unordered"), ("02  STRUCTURE", "validated · modelled"),
              ("03  SYSTEM", "services that act on it")]
    for z, (head, sub) in enumerate(labels):
        b.append(text(ZONES[z] + 14, BAND_Y + 20, head, "m f10 ink k"))
        b.append(text(ZONES[z] + 14, BAND_Y + 35, sub, "m f9 fa"))
    for gx, label in ((ZONES[1], "VALIDATE"), (ZONES[2], "INFER")):
        b.append(f'<path class="ln2" stroke-dasharray="3 4" d="M{f(gx)} {BAND_Y}V{BAND_Y + BAND_H}"/>')
        b.append(text(gx, BAND_Y + BAND_H + 20, label, "m f8 fa k", "middle"))

    pts = [(ZONES[1] + (ZONES[2] - ZONES[1]) * q / 48) for q in range(49)]
    b.append('<path class="ln2" stroke-dasharray="2 5" d="M' + "L".join(f"{f(x)} {f(curve(x))}" for x in pts) + '"/>')

    styles, shapes, entry = _particles(t, rng)
    edges = [(entry, NODES["n1"]), (entry, NODES["n2"])]
    edges += [(NODES[a], NODES[c]) for a in ("n1", "n2") for c in ("n3", "n4", "n5")]
    edges += [(NODES[a], NODES[c]) for a in ("n3", "n4", "n5") for c in ("api", "alert")]
    b.append('<path class="ln" d="' + "".join(f"M{f(a[0])} {f(a[1])}L{f(c[0])} {f(c[1])}" for a, c in edges) + '"/>')
    for key, (nx, ny) in NODES.items():
        stroke = "sa" if key == "alert" else "ln2"
        geom = f'x="{f(nx - 3.5)}" y="{f(ny - 3.5)}" width="7" height="7"'
        b.append(f'<rect class="bg" {geom}/><rect class="{stroke}" {geom}/>')
    b.append(text(NODES["api"][0] + 12, NODES["api"][1] + 3.5, "api", "m f9 mu"))
    b.append(text(NODES["alert"][0] + 12, NODES["alert"][1] + 3.5, "alert", "m f9 ac"))
    b.append(f'<g transform="translate({NODES["alert"][0]} {NODES["alert"][1]})">'
             f'<rect class="pulse sa" x="-3.5" y="-3.5" width="7" height="7" vector-effect="non-scaling-stroke"/></g>')
    b += shapes

    title = "Christian Deluca — applied AI and software engineering"
    desc = ("Hero sheet. The name Christian Deluca is plotted in custom monoline lettering. Below it: "
            "Applied AI and software engineering, from raw signal to running system. MSc Human-Centered AI at DTU, "
            "Student Assistant at Copenhagen Business School, BSc in AI and Data Analytics. A conceptual band shows "
            "noisy samples passing a validation gate, settling onto a modelled signal and routing to an API or an alert.")
    return document(W, H, title, desc, css(t, "\n".join(styles)), b)
