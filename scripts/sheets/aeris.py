"""Sheet 02: AERIS. Conceptual drone view of an offshore turbine with staged perception overlays.

The scene is a line drawing, not imagery; the overlays show what the pipeline is meant to
produce, not results. Inspections of this kind are flown with the rotor locked, so the
blades are deliberately static.
"""
from __future__ import annotations

import math
import random

from .common import REV, css, document, f, frame, sheet_header, text, title_block

W, H = 960, 556
VX, VY, VW, VH = 40, 140, 600, 330
CYCLE = 12.0
HUB = (VX + VW / 2, VY + VH / 2)
BLADE = 130.0


def _blade(hx, hy, deg, length):
    a = math.radians(deg)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    fr = [0.06, 0.18, 0.35, 0.55, 0.75, 0.92, 1.0]
    lead = [3.5, 4.5, 4.0, 3.2, 2.3, 1.4, 0.6]
    trail = [3.5, 7.0, 6.2, 4.8, 3.4, 2.0, 0.6]
    side_a = [(hx + ux * length * q + nx * w, hy + uy * length * q + ny * w) for q, w in zip(fr, lead)]
    side_b = [(hx + ux * length * q - nx * w, hy + uy * length * q - ny * w) for q, w in zip(fr, trail)]
    return side_a + side_b[::-1]


def _poly(pts, cls, extra=""):
    return f'<path class="{cls}"{extra} d="M' + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + 'Z"/>'


def _small_turbine(cx, base, hub, blade, a0):
    d = f"M{f(cx)} {f(base)}L{f(cx)} {f(hub)}"
    for k in range(3):
        a = math.radians(a0 + 120 * k)
        d += f"M{f(cx)} {f(hub)}L{f(cx + blade * math.cos(a))} {f(hub + blade * math.sin(a))}"
    return f'<path class="ln2" d="{d}"/>'


def _box(i, x1, y1, x2, y2, label, tone, tab):
    stroke, fill = ("sa", "ac") if tone == "acc" else ("ss", "sg")
    c = 7
    corners = (f"M{f(x1)} {f(y1 + c)}V{f(y1)}H{f(x1 + c)}M{f(x2 - c)} {f(y1)}H{f(x2)}V{f(y1 + c)}"
               f"M{f(x2)} {f(y2 - c)}V{f(y2)}H{f(x2 - c)}M{f(x1 + c)} {f(y2)}H{f(x1)}V{f(y2 - c)}")
    tw = len(label) * 5.4 + 10
    tx = {"tl": x1, "tr": x2, "bl": x1, "br": x2 - tw}[tab]
    ty = {"tl": y1 - 13, "tr": y1, "bl": y2, "br": y2}[tab]
    return (f'<g class="d{i}"><rect class="{stroke}" opacity=".4" x="{f(x1)}" y="{f(y1)}" '
            f'width="{f(x2 - x1)}" height="{f(y2 - y1)}"/>'
            f'<path class="{stroke}" stroke-width="1.6" d="{corners}"/>'
            f'<rect class="{fill}" x="{f(tx)}" y="{f(ty)}" width="{f(tw)}" height="13"/>'
            + text(tx + 5, ty + 9.5, label, "m f8 bgt") + "</g>")


def build(t: dict) -> str:
    b = frame(W, H)
    b += sheet_header(2, "AERIS", "Industrial drone perception",
                      "frames → preprocess → detect → track → report", "ACTIVE DEVELOPMENT")

    b.append(f'<defs><clipPath id="vp"><rect x="{VX}" y="{VY}" width="{VW}" height="{VH}"/></clipPath>'
             f'<linearGradient id="trail" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["sig"]}" '
             f'stop-opacity="0"/><stop offset="1" stop-color="{t["sig"]}" stop-opacity=".16"/></linearGradient></defs>')
    b.append(f'<rect class="pn" x="{VX}" y="{VY}" width="{VW}" height="{VH}"/>')

    scene = []
    horizon = VY + 200
    rng = random.Random(5)
    for k in range(1, 10):
        y = horizon + (VH - 200) * (k / 9.5) ** 1.7
        dash = f"{2 + k * 1.5:.0f} {6 + k * 4}"
        scene.append(f'<path class="ln" stroke-dasharray="{dash}" stroke-dashoffset="{rng.randint(0, 30)}" '
                     f'd="M{VX} {f(y)}H{VX + VW}"/>')
    scene.append(f'<path class="ln2" d="M{VX} {horizon}H{VX + VW}"/>')
    scene.append(_small_turbine(104, horizon + 1, horizon - 42, 26, -75))
    scene.append(_small_turbine(172, horizon + 1, horizon - 29, 18, -100))
    scene.append(_small_turbine(560, horizon + 1, horizon - 34, 21, -60))

    hx, hy = HUB
    tower = [(hx - 3.5, hy + 8), (hx + 3.5, hy + 8), (hx + 6, 428), (hx - 6, 428)]
    scene.append(_poly(tower, "bg"))
    scene.append(_poly(tower, "si", ' stroke-width="1.2"'))
    scene.append(f'<path class="ln2" d="' + "".join(f"M{f(hx - 4)} {y}H{f(hx + 4)}" for y in (320, 352, 384)) + '"/>')
    scene.append(f'<rect class="bg" x="{f(hx - 8)}" y="428" width="16" height="18"/>'
                 f'<rect class="si" stroke-width="1.2" x="{f(hx - 8)}" y="428" width="16" height="18"/>'
                 f'<path class="si" stroke-width="1.2" d="M{f(hx - 14)} 428H{f(hx + 14)}"/>'
                 f'<path class="ln2" d="M{f(hx - 22)} 449H{f(hx - 12)}M{f(hx + 12)} 449H{f(hx + 24)}"/>')
    scene.append(f'<rect class="bg" x="{f(hx - 4)}" y="{f(hy - 7)}" width="44" height="14"/>'
                 f'<rect class="si" stroke-width="1.2" x="{f(hx - 4)}" y="{f(hy - 7)}" width="44" height="14"/>')
    blades = {deg: _blade(hx, hy, deg, BLADE) for deg in (-90, 30, 150)}
    for pts in blades.values():
        scene.append(_poly(pts, "bg"))
        scene.append(_poly(pts, "si", ' stroke-width="1.2" stroke-linejoin="round"'))
    scene.append(f'<circle class="bg" cx="{f(hx)}" cy="{f(hy)}" r="6.5"/>'
                 f'<circle class="si" stroke-width="1.2" cx="{f(hx)}" cy="{f(hy)}" r="6.5"/>')
    a = math.radians(150)
    ax, ay = hx + BLADE * 0.72 * math.cos(a), hy + BLADE * 0.72 * math.sin(a)
    scene.append(f'<path class="si" stroke-width=".9" d="M{f(ax - 2)} {f(ay + 0.5)}l3 -1.6M{f(ax + 0.5)} {f(ay + 2)}l2.4 -1.2"/>')

    bx = [p[0] for p in blades[30]]
    by = [p[1] for p in blades[30]]
    boxes = [
        ("nacelle", hx - 11, hy - 12, hx + 46, hy + 12, "sig", "tr"),
        ("blade", min(bx) + 8, min(by) - 4, max(bx) + 5, max(by) + 5, "sig", "br"),
        ("tower", hx - 11, hy + 12, hx + 11, 450, "sig", "bl"),
        ("candidate", ax - 9, ay - 8, ax + 9, ay + 8, "acc", "bl"),
    ]
    det_css = []
    for i, (label, x1, y1, x2, y2, tone, tab) in enumerate(boxes):
        scene.append(_box(i, x1, y1, x2, y2, label, tone, tab))
        on = max(1.0, (y1 - VY) / VH * 40)
        det_css.append(f".d{i}{{animation:d{i} {CYCLE:g}s linear infinite}}"
                       f"@keyframes d{i}{{0%,{on - 1:.1f}%{{opacity:0}}{on + 1:.1f}%,86%{{opacity:1}}92%,100%{{opacity:0}}}}")
    scene.append(f'<g transform="translate({f(ax)} {f(ay)})"><circle class="pulse sa" r="3" '
                 f'vector-effect="non-scaling-stroke"/></g>')
    b.append('<g clip-path="url(#vp)"><g class="hover">' + "".join(scene) + "</g>"
             f'<g class="scan" opacity="0"><rect x="{VX}" y="{VY - 44}" width="{VW}" height="44" fill="url(#trail)"/>'
             f'<rect class="sg" x="{VX}" y="{VY}" width="{VW}" height="1"/></g></g>')

    # HUD: fixed to the camera, not the scene.
    i, L = 10, 18
    hud = (f"M{VX + i} {VY + i + L}V{VY + i}H{VX + i + L}M{VX + VW - i - L} {VY + i}H{VX + VW - i}V{VY + i + L}"
           f"M{VX + VW - i} {VY + VH - i - L}V{VY + VH - i}H{VX + VW - i - L}"
           f"M{VX + i + L} {VY + VH - i}H{VX + i}V{VY + VH - i - L}")
    cx, cy = VX + VW / 2, VY + VH / 2
    r, a = 20, 7  # corner reticle, placed between the blade directions
    hud += "".join(f"M{f(cx + sx * r)} {f(cy + sy * (r - a))}V{f(cy + sy * r)}H{f(cx + sx * (r - a))}"
                   for sx in (-1, 1) for sy in (-1, 1))
    b.append(f'<path class="si" stroke-width="1.2" d="{hud}"/>')
    ticks = "".join(f"M{VX} {y}H{VX + (7 if (y - VY) % 50 == 0 else 4)}" for y in range(VY + 30, VY + VH - 20, 10))
    b.append(f'<path class="ln2" d="{ticks}"/>')
    b.append(text(VX + 34, VY + 26, "CAM-0 · CONCEPT VIEW", "m f9 ink k"))
    b.append(text(VX + VW - 34, VY + 26, "ILLUSTRATION · NOT MODEL OUTPUT", "m f9 ac k", "end"))
    b.append(text(VX + 34, VY + VH - 16, "SCENE: OFFSHORE TURBINE, ROTOR LOCKED", "m f8 mu k"))
    b.append(f'<rect class="ln" x="{VX + 0.5}" y="{VY + 0.5}" width="{VW - 1}" height="{VH - 1}"/>')

    # Perception pipeline, with the active stage following the scan cycle.
    stages = [("01", "FRAME", "image & video input"), ("02", "PREPROCESS", "OpenCV"),
              ("03", "DETECT", "YOLO · PyTorch"), ("04", "TRACK", "identity across frames"),
              ("05", "REPORT", "inspection findings")]
    sx, sw, sh, sg = 660, 260, 54, 15
    for k, (idx, name, sub) in enumerate(stages):
        y = VY + k * (sh + sg)
        b.append(f'<rect class="ln2" x="{sx + 0.5}" y="{y + 0.5}" width="{sw - 1}" height="{sh - 1}"/>')
        b.append(text(sx + 16, y + 23, idx, "m f9 fa"))
        b.append(text(sx + 40, y + 23, name, "m f11 ink k"))
        b.append(text(sx + 40, y + 41, sub, "s f11 mu"))
        if k < len(stages) - 1:
            ay2 = y + sh + sg
            b.append(f'<path class="ln2" d="M{sx + 26} {y + sh}V{ay2}M{sx + 23} {ay2 - 4}L{sx + 26} {ay2}L{sx + 29} {ay2 - 4}"/>')
    b.append(f'<g class="hl"><rect class="si" stroke-width="1.3" x="{sx + 0.5}" y="{VY + 0.5}" width="{sw - 1}" height="{sh - 1}"/>'
             f'<rect class="sg" x="{sx}" y="{VY}" width="3" height="{sh}"/></g>')
    o = [k * (sh + sg) for k in range(5)]
    hl = (f"0%,5%{{transform:translateY(0);opacity:1}}7%,13%{{transform:translateY({o[1]}px)}}"
          f"15%,43%{{transform:translateY({o[2]}px)}}45%,69%{{transform:translateY({o[3]}px)}}"
          f"71%,90%{{transform:translateY({o[4]}px);opacity:1}}93%{{transform:translateY({o[4]}px);opacity:0}}"
          f"94%{{transform:translateY(0);opacity:0}}98%,100%{{transform:translateY(0);opacity:1}}")

    b += title_block(486, [
        ("PROJECT", "AERIS", 0.9, "ink"), ("SCOPE", "perception for industrial inspection", 2.4, "ink"),
        ("SCENE", "conceptual · not model output", 2.0, "ac"), ("SCALE", "NTS", 0.6, "ink"),
        ("STATUS", "in development", 1.25, "ink"), ("REV", REV, 0.8, "ink"),
    ])

    extra = (
        "".join(det_css)
        + f".scan{{animation:scan {CYCLE:g}s linear infinite}}"
        f"@keyframes scan{{0%{{transform:translateY(0);opacity:0}}2%{{opacity:1}}"
        f"40%{{transform:translateY({VH}px);opacity:1}}42%,100%{{transform:translateY({VH}px);opacity:0}}}}"
        ".hover{animation:hover 9s ease-in-out infinite alternate}"
        "@keyframes hover{from{transform:translate(0,0)}to{transform:translate(-3px,2px)}}"
        f".hl{{animation:hl {CYCLE:g}s ease-in-out infinite}}@keyframes hl{{{hl}}}"
    )
    title = "AERIS — industrial drone perception (conceptual sheet, not model output)"
    desc = ("Sheet 02. A line drawing of an offshore wind turbine seen from a drone camera, rotor locked. A scan line "
            "passes over the frame and conceptual detection boxes appear for the nacelle, a blade, the tower and a "
            "surface-anomaly candidate. Beside it, the planned perception pipeline: frame input, OpenCV preprocessing, "
            "YOLO detection in PyTorch, tracking and inspection reporting. Illustration only, not model output. "
            "Status: in development.")
    return document(W, H, title, desc, css(t, extra), b)
