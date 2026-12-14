"""Sheet 01: TickRadar. Pipeline flow, scrolling synthetic price stream, synchronised event log.

Everything on this sheet is synthetic. Flags are *computed* from the synthetic series with a
causal rolling z-score, so the chart, markers and log agree with each other.
"""
from __future__ import annotations

import math
import random

from .common import REV, css, document, f, frame, sheet_header, text, title_block

W, H = 960, 556
N, DX, PERIOD = 192, 4, 64.0          # samples per loop, px per sample, seconds per loop
CX0, CX1, CY0, CY1 = 56, 624, 270, 448  # chart window
WINDOW, Z = 24, 3.0
LOG_LINES, LINE_H, VISIBLE = 32, 22, 8


def _series():
    rng = random.Random(7)
    v, x = [], 0.0
    for _ in range(N):
        x += -0.07 * x + rng.gauss(0, 1.0)
        v.append(x)
    drift = v[-1] - v[0]
    v = [y - drift * i / (N - 1) + 3.5 * math.sin(2 * math.pi * i / N) for i, y in enumerate(v)]
    for a, z in ((54, 4.2), (122, -4.7), (171, 3.9)):  # planted single-tick dislocations
        prev = [v[(a - k) % N] for k in range(1, WINDOW + 1)]
        mu = sum(prev) / WINDOW
        sd = (sum((p - mu) ** 2 for p in prev) / WINDOW) ** 0.5
        v[a] = mu + z * sd
    stats = []
    for i in range(N):
        prev = [v[(i - k) % N] for k in range(1, WINDOW + 1)]
        mu = sum(prev) / WINDOW
        sd = (sum((p - mu) ** 2 for p in prev) / WINDOW) ** 0.5
        stats.append((mu, sd, (v[i] - mu) / sd))
    return v, stats


def build(t: dict) -> str:
    v, stats = _series()
    flags = [i for i, (_, _, z) in enumerate(stats) if abs(z) > Z]
    lo = min(min(v), min(m - Z * s for m, s, _ in stats))
    hi = max(max(v), max(m + Z * s for m, s, _ in stats))
    Y = lambda val: CY1 - 8 - (val - lo) / (hi - lo) * (CY1 - CY0 - 16)  # noqa: E731
    X = lambda i: CX0 + i * DX  # noqa: E731
    lead = (CX1 - CX0) // DX  # sample index under the cursor at t=0

    b = frame(W, H)
    b += sheet_header(1, "TICKRADAR", "Market surveillance & anomaly detection",
                      "ingest → validate → persist → detect → serve", "ACTIVE DEVELOPMENT")

    # Pipeline: packets travel behind the stage boxes, visible only in the gaps.
    stages = [("01", "INGEST", "WebSocket streams"), ("02", "VALIDATE", "schema · normalise"),
              ("03", "PERSIST", "PostgreSQL"), ("04", "DETECT", "anomaly model"),
              ("05", "SERVE", "REST API · monitoring")]
    bw, gap, py = 150, 32.5, 142
    b.append(f'<path class="ln2" d="M20 {py + 26}H940"/>')
    travel = 9.0
    for k in range(6):
        cls = "pkf" if k == 0 else "pk"
        phase = (k * 1.5) / travel
        b.append(f'<rect class="sg {cls}" x="-3" y="{py + 24.5}" width="6" height="3" '
                 f'transform="translate({f(20 + 920 * phase)} 0)" style="animation-delay:-{k * 1.5:g}s"/>')
    b.append(f'<rect class="sg rj" x="-3" y="{py + 24.5}" width="6" height="3" transform="translate(-20 0)"/>')
    for i, (idx, name, sub) in enumerate(stages):
        x = 40 + i * (bw + gap)
        b.append(f'<rect class="bg" x="{f(x)}" y="{py}" width="{bw}" height="52"/>')
        b.append(f'<rect class="ln2" x="{f(x + 0.5)}" y="{py + 0.5}" width="{bw - 1}" height="51"/>')
        b.append(text(x + 12, py + 21, idx, "m f9 fa"))
        b.append(text(x + 32, py + 21, name, "m f11 ink k"))
        b.append(text(x + 12, py + 39, sub, "s f11 mu"))
    rx = 40 + 2 * bw + 1.5 * gap
    fx = 40 + 4 * bw + 3.5 * gap
    b.append(f'<path class="ln2" stroke-dasharray="2 3" d="M{f(rx)} {py + 30}V{py + 58}"/>')
    b.append(text(rx, py + 72, "dead-letter", "m f8 fa", "middle"))
    b.append(text(fx, py + 72, "flagged", "m f8 ac", "middle"))

    # Chart panel.
    b.append('<rect class="pn" x="40" y="238" width="600" height="232"/>')
    b.append('<rect class="ln" x="40.5" y="238.5" width="599" height="231"/>')
    b.append(text(56, 258, "FIG. 1  PRICE STREAM · ROLLING ±3σ ENVELOPE", "m f9 mu k"))
    b.append(text(624, 258, "SYNTHETIC DATA", "m f9 ac k", "end"))
    b.append('<defs><clipPath id="chart"><rect x="56" y="266" width="568" height="186"/></clipPath>'
             '<clipPath id="log"><rect x="660" y="266" width="260" height="186"/></clipPath>'
             f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["panel"]}"/>'
             f'<stop offset="1" stop-color="{t["panel"]}" stop-opacity="0"/></linearGradient></defs>')
    b.append('<path class="ln" d="' + "".join(f"M{CX0} {y}H{CX1}" for y in (292, 336, 380, 424)) + '"/>')
    b.append(f'<path class="ln2" d="M{CX0} {CY1}H{CX1}"/>')

    idx = range(2 * N + 1)
    up = [f"{f(X(i))} {f(Y(stats[i % N][0] + Z * stats[i % N][1]))}" for i in idx]
    dn = [f"{f(X(i))} {f(Y(stats[i % N][0] - Z * stats[i % N][1]))}" for i in reversed(idx)]
    mean = "M" + "L".join(f"{f(X(i))} {f(Y(stats[i % N][0]))}" for i in idx)
    price = "M" + "L".join(f"{f(X(i))} {f(Y(v[i % N]))}" for i in idx)
    grid = "".join(f"M{CX0 + g} {CY0}V{CY1}" for g in range(0, 2 * N * DX, 48))
    scroll = [f'<path class="ln" opacity=".55" d="{grid}"/>',
              f'<path class="sg" opacity=".11" d="M{"L".join(up)}L{"L".join(dn)}Z"/>',
              f'<path class="ss" opacity=".55" stroke-dasharray="3 3" d="{mean}"/>',
              f'<path class="si" stroke-width="1.5" stroke-linejoin="round" d="{price}"/>']
    for a in flags:
        z = stats[a][2]
        for rep in (0, 1):
            x, y = X(a + rep * N), Y(v[a])
            ly = y + 18 if y < CY0 + 24 else y - 10
            scroll.append(f'<path class="sa" opacity=".6" stroke-dasharray="2 3" d="M{f(x)} {f(y + 6)}V{CY1}"/>')
            scroll.append(f'<circle class="sa" stroke-width="1.4" cx="{f(x)}" cy="{f(y)}" r="5.5"/>')
            scroll.append(text(x + 9, ly, f"z {z:+.1f}", "m f9 ac"))
    b.append('<g clip-path="url(#chart)"><g class="scroll">' + "".join(scroll) + "</g></g>")

    # Cursor: the newest sample, tracking the stream as it scrolls.
    b.append(f'<path class="ln2" d="M{CX1} {CY0}V{CY1}"/>')
    cur = "".join(f"{100 * k / N:.3f}%{{transform:translate({CX1}px,{f(Y(v[(lead + k) % N]))}px)}}"
                  for k in range(N + 1))
    b.append(f'<g class="cur" transform="translate({CX1} {f(Y(v[lead % N]))})">'
             '<circle r="7" class="ink" opacity=".12"/><circle r="2.8" class="ink"/></g>')

    # Event log, synchronised with the cursor: a flag line appears as the spike reaches it.
    step = PERIOD / LOG_LINES
    flag_at = {}
    for a in flags:
        t_hit = ((a - lead) % N) / N * PERIOD
        flag_at[(int(t_hit // step) + VISIBLE - 1) % LOG_LINES] = stats[a][2]
    rng = random.Random(3)
    entries = []
    for j in range(LOG_LINES):
        if j in flag_at:
            entries.append(("flag", "SYN-A", f"|z| {abs(flag_at[j]):.1f} > {Z:.1f}", "ac", "ac"))
        elif j in (6, 21):
            entries.append(("drop", "SYN-C", "malformed", "mu", "mu"))
        elif j % 5 == 2:
            entries.append(("db", "batch", "persisted", "mu", "ink"))
        else:
            entries.append(("ok", rng.choice(["SYN-A", "SYN-B", "SYN-C"]), "validated", "mu", "ink"))
    b.append('<rect class="pn" x="660" y="238" width="260" height="232"/>'
             '<rect class="ln" x="660.5" y="238.5" width="259" height="231"/>')
    b.append(text(676, 258, "EVENTS", "m f9 mu k"))
    b.append(text(904, 258, "SYNTHETIC", "m f9 ac k", "end"))
    lines = []
    for j in range(LOG_LINES + VISIBLE):
        kind, sym, msg, kc, mc = entries[j % LOG_LINES]
        y = 283 + j * LINE_H
        lines.append(f'<text x="676" y="{y}" class="m f10">'
                     f'<tspan class="fa">›</tspan><tspan x="690" class="{kc}">{kind}</tspan>'
                     f'<tspan x="728" class="mu">{sym}</tspan><tspan x="778" class="{mc}">{msg}</tspan></text>')
    b.append('<g clip-path="url(#log)"><g class="log">' + "".join(lines) + "</g>"
             '<rect x="660" y="266" width="260" height="26" fill="url(#fade)"/>'
             '<rect x="660" y="426" width="260" height="26" fill="url(#fade)" transform="rotate(180 790 439)"/></g>')
    log_frames = []
    for k in range(LOG_LINES):
        a, hold = 100 * k / LOG_LINES, 100 * (k + 0.85) / LOG_LINES
        log_frames.append(f"{a:.3f}%,{hold:.3f}%{{transform:translateY(-{k * LINE_H}px)}}")
    log_frames.append(f"100%{{transform:translateY(-{LOG_LINES * LINE_H}px)}}")

    b += title_block(486, [
        ("PROJECT", "TickRadar", 1.0, "ink"), ("SCOPE", "streaming ingestion → anomaly detection", 2.5, "ink"),
        ("DATA", "synthetic · illustrative", 1.6, "ac"), ("SCALE", "NTS", 0.6, "ink"),
        ("STATUS", "in development", 1.25, "ink"), ("REV", REV, 0.8, "ink"),
    ])

    pct = lambda x: 100 * (x - 20) / 920  # noqa: E731
    extra = (
        f".scroll{{animation:scroll {PERIOD:g}s linear infinite}}"
        f"@keyframes scroll{{to{{transform:translateX(-{N * DX}px)}}}}"
        f".cur{{animation:cur {PERIOD:g}s linear infinite}}@keyframes cur{{{cur}}}"
        f".log{{animation:log {PERIOD:g}s infinite}}@keyframes log{{{''.join(log_frames)}}}"
        f".pk,.pkf{{animation:pk {travel:g}s linear infinite}}.pkf{{animation-name:pk,pkf}}"
        f"@keyframes pk{{from{{transform:translateX(20px)}}to{{transform:translateX(940px)}}}}"
        f"@keyframes pkf{{0%,{pct(fx - 16):.1f}%{{fill:{t['sig']}}}{pct(fx):.1f}%,100%{{fill:{t['acc']}}}}}"
        f".rj{{animation:rj {travel:g}s linear -4s infinite}}"
        f"@keyframes rj{{0%{{transform:translate(20px,0);fill:{t['sig']};opacity:1}}"
        f"{pct(rx):.1f}%{{transform:translate({f(rx)}px,0);fill:{t['sig']};opacity:1}}"
        f"{pct(rx) + 3:.1f}%{{fill:{t['acc']}}}"
        f"{pct(rx) + 9:.1f}%,100%{{transform:translate({f(rx)}px,24px);fill:{t['acc']};opacity:0}}}}"
    )
    title = "TickRadar — market surveillance and anomaly detection (conceptual sheet, synthetic data)"
    desc = ("Sheet 01. Planned TickRadar pipeline: WebSocket ingest, validation and normalisation, PostgreSQL "
            "persistence, an anomaly model, and a REST API with monitoring. Figure 1 shows a synthetic price stream "
            "with a rolling three-sigma envelope; points outside it are flagged and appear in a synthetic event log. "
            "All data is synthetic and illustrative, not output from the project. Status: in development.")
    return document(W, H, title, desc, css(t, extra), b)


def flags_report() -> list[tuple[int, float]]:
    _, stats = _series()
    return [(i, round(s[2], 2)) for i, s in enumerate(stats) if abs(s[2]) > Z]
