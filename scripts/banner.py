"""Profile banner: a slowly flowing ribbon of fine lines behind the name.

Two layouts share one design: "wide" (900x200, ribbon on the right) and "narrow"
(480x220, ribbon under the text) for phones, so the type stays large on a small screen.

Motion (CSS only, so it works inside a GitHub <img>):
  - the ribbon drifts one full wavelength to the right, then loops seamlessly
  - a few light pulses travel along single lines
  - a handful of particles twinkle
  - the name and tagline fade in once
With prefers-reduced-motion the banner is a finished still.
"""
from __future__ import annotations

import math
import random

THEMES = {
    "dark": {
        "bg": ("#060A18", "#0A1230", "#101C4A"), "edge": "#6F8CFF", "edge_op": ".22",
        "glow1": "#3D6BFF", "glow1_op": ".34", "glow2": "#8A63FF", "glow2_op": ".26",
        "ramp": ("#5BD8FF", "#4E7DFF", "#9B7BFF"), "line_w": 1.25,
        "name": "#FFFFFF", "tag": "#AFC0E8", "sub": "#8CA0CC", "dot": "#5BD8FF", "pulse": "#FFFFFF", "dust": "#BFD4FF",
    },
    "light": {
        "bg": ("#FFFFFF", "#F0F4FF", "#E3EBFF"), "edge": "#2F5BFF", "edge_op": ".18",
        "glow1": "#7FA2FF", "glow1_op": ".30", "glow2": "#B49CFF", "glow2_op": ".28",
        "ramp": ("#0A9BD6", "#1B55F0", "#7A4DFF"), "line_w": 1.25,
        "name": "#0A1130", "tag": "#3A4E85", "sub": "#52669A", "dot": "#1B55F0", "pulse": "#1B55F0", "dust": "#4C6DE0",
    },
}

LAYOUTS = {
    "wide": dict(
        w=900, h=200, lam=600, cy=100, drift=10, amp=(66, 38), fade=(420, 900, .42),
        glow1=(720, 95, 330), glow2=(880, 10, 240), dust=(470, 880, 26, 176),
        bar=(56, 36), name=(56, 90, 56, 470), dot=(60, 122), tag=(73, 129, 22, 372),
        sub=(56, 160, 15, ["MSc Human-Centered AI @ DTU | Student Assistant @ CBS"]),
    ),
    "narrow": dict(
        w=480, h=250, lam=480, cy=214, drift=5, amp=(26, 15), fade=(0, 480, .2),
        glow1=(330, 245, 300), glow2=(470, 20, 220), dust=(20, 460, 188, 242),
        bar=(36, 28), name=(36, 80, 46, 380), dot=(40, 111), tag=(52, 118, 19, 300),
        sub=(36, 146, 16, ["MSc Human-Centered AI @ DTU", "Student Assistant @ CBS"]),
    ),
}
FONT = ("'Inter','SF Pro Display',-apple-system,BlinkMacSystemFont,'Segoe UI Variable Display',"
        "'Segoe UI',system-ui,'Helvetica Neue',Arial,sans-serif")
STEP = 10


def n(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def ribbon(L, x0, count, m, amp, phase_step, phase0, wave_seed):
    """Paths for one ribbon layer. Every line repeats every lam/m, so a lam-wide drift loops cleanly."""
    paths = []
    for i in range(count):
        a = amp * (0.45 + 0.55 * abs(math.sin(i * 0.7 + wave_seed)))
        ph = phase0 + i * phase_step
        pts = []
        for x in range(x0, L["w"] + 1, STEP):
            y = (L["cy"] + L["drift"] * math.sin(2 * math.pi * x / L["lam"] + 1.1)
                 + a * math.sin(2 * math.pi * m * x / L["lam"] + ph))
            pts.append(f"{x} {n(y)}")
        paths.append("M" + "L".join(pts))
    return paths


def build(t: dict, layout: str = "wide") -> str:
    L = LAYOUTS[layout]
    W, H, lam = L["w"], L["h"], L["lam"]
    # Paths start one wavelength left of the first visible point, so the drift never exposes a gap.
    # The colour ramp spans exactly two wavelengths, so the colours loop with the geometry.
    x0 = L["fade"][0] - lam
    ramp_x2 = x0 + 2 * lam
    rng = random.Random(2026)
    main = ribbon(L, x0, 18, 1, L["amp"][0], 0.36, 0.0, 0.3)
    fine = ribbon(L, x0, 10, 2, L["amp"][1], 0.65, 1.0, 1.1)

    defs = [f'<path id="a{i}" fill="none" pathLength="100" d="{d}"/>' for i, d in enumerate(main)]
    defs += [f'<path id="b{i}" fill="none" d="{d}"/>' for i, d in enumerate(fine)]

    r0, r1, r2 = t["ramp"]
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>'
                    for o, c in ((0, r0), (.125, r1), (.25, r2), (.5, r0), (.625, r1), (.75, r2), (1, r0)))
    fa, fb, fo = L["fade"]
    g1, g2 = L["glow1"], L["glow2"]
    head = (
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"][0]}"/>'
        f'<stop offset=".6" stop-color="{t["bg"][1]}"/><stop offset="1" stop-color="{t["bg"][2]}"/></linearGradient>'
        f'<radialGradient id="g1" cx="{g1[0]}" cy="{g1[1]}" r="{g1[2]}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{t["glow1"]}" stop-opacity="{t["glow1_op"]}"/>'
        f'<stop offset="1" stop-color="{t["glow1"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="g2" cx="{g2[0]}" cy="{g2[1]}" r="{g2[2]}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{t["glow2"]}" stop-opacity="{t["glow2_op"]}"/>'
        f'<stop offset="1" stop-color="{t["glow2"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="ramp" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{ramp_x2}" y2="0">{stops}</linearGradient>'
        f'<linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="{fa}" y1="0" x2="{fb}" y2="0">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="{fo}" stop-color="#fff"/>'
        f'<stop offset=".95" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/></linearGradient>'
        f'<mask id="reveal"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>'
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
        f'<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{r0}"/>'
        f'<stop offset="1" stop-color="{r2}"/></linearGradient>'
    )

    body = [f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/>',
            f'<rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/>']

    layer_a = "".join(
        f'<use href="#a{i}" stroke-opacity="{n(0.38 + 0.57 * abs(math.sin(i * 1.3)))}"/>' for i in range(len(main)))
    layer_b = "".join(f'<use href="#b{i}" stroke-opacity=".27"/>' for i in range(len(fine)))
    pulses = "".join(
        f'<use href="#a{i}" class="pulse" style="animation-duration:{dur}s;animation-delay:-{dl}s"/>'
        for i, dur, dl in ((2, 11, 2), (6, 14, 9), (9, 12, 5), (13, 15, 1)))
    body.append(
        '<g mask="url(#reveal)" class="fadein">'
        f'<g class="drift2" fill="none" stroke="url(#ramp)" stroke-width="{t["line_w"] * 0.7:.2f}">{layer_b}</g>'
        f'<g class="drift1" fill="none" stroke="url(#ramp)" stroke-width="{t["line_w"]}">{layer_a}'
        f'<g stroke="{t["pulse"]}" stroke-opacity=".85" stroke-width="1.9" stroke-linecap="round" '
        f'stroke-dasharray="2.5 97.5">{pulses}</g></g></g>'
    )

    dx0, dx1, dy0, dy1 = L["dust"]
    dust = []
    for _ in range(18):
        x, y = rng.uniform(dx0, dx1), rng.uniform(dy0, dy1)
        dust.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rng.uniform(.8, 1.7))}" class="dust" '
                    f'style="animation-delay:-{n(rng.uniform(0, 6))}s;animation-duration:{n(rng.uniform(3.5, 6.5))}s"/>')
    body.append(f'<g fill="{t["dust"]}" mask="url(#reveal)">{"".join(dust)}</g>')

    bx, by = L["bar"]
    nx, ny, nsize, nlen = L["name"]
    ox, oy = L["dot"]
    tx, ty, tsize, tlen = L["tag"]
    sx, sy, ssize, slines = L["sub"]
    sub = "".join(
        f'<text x="{sx}" y="{sy + k * round(ssize * 1.45)}" class="sub" fill="{t["sub"]}" style="font-size:{ssize}px" '
        f'textLength="{round(len(line) * ssize * 0.52)}" lengthAdjust="spacingAndGlyphs">{line}</text>'
        for k, line in enumerate(slines))
    body.append(
        f'<g class="rise"><rect x="{bx}" y="{by}" width="44" height="3" rx="1.5" fill="url(#bar)"/>'
        f'<text x="{nx}" y="{ny}" class="name" fill="{t["name"]}" style="font-size:{nsize}px" textLength="{nlen}" '
        f'lengthAdjust="spacingAndGlyphs">Christian Deluca</text></g>'
        f'<g class="rise2"><circle cx="{ox}" cy="{oy}" r="3.2" fill="{t["dot"]}"/>'
        f'<text x="{tx}" y="{ty}" class="tag" fill="{t["tag"]}" style="font-size:{tsize}px" textLength="{tlen}" '
        f'lengthAdjust="spacingAndGlyphs">Applied AI &amp; Software Engineering</text>{sub}</g></g>'
    )
    body.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" '
                f'stroke="{t["edge"]}" stroke-opacity="{t["edge_op"]}"/>')

    css = (
        f".name{{font-family:{FONT};font-weight:700;letter-spacing:-.02em}}.tag{{font-family:{FONT};font-weight:500}}.sub{{font-family:{FONT};font-weight:500;letter-spacing:.01em}}"
        ".drift1{animation:drift 30s linear infinite}.drift2{animation:drift 46s linear infinite}"
        f"@keyframes drift{{to{{transform:translateX({lam}px)}}}}"
        ".pulse{animation:run 12s linear infinite}@keyframes run{to{stroke-dashoffset:-100}}"
        ".dust{animation:tw 5s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.15}50%{opacity:.85}}"
        ".fadein{animation:fi 1.8s ease-out both}@keyframes fi{from{opacity:0}to{opacity:1}}"
        ".rise{animation:up .9s cubic-bezier(.2,.7,.2,1) both}"
        ".rise2{animation:up .9s cubic-bezier(.2,.7,.2,1) .25s both}"
        "@keyframes up{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    title = "Christian Deluca, Applied AI &amp; Software Engineering"
    desc = ("Banner with the name Christian Deluca, the line Applied AI and Software Engineering, and the subtitle "
            "MSc Human-Centered AI at DTU, Student Assistant at CBS, over slowly flowing lines of light.")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-labelledby="t d">\n<title id="t">{title}</title>\n'
        f'<desc id="d">{desc}</desc>\n<style>{css}</style>\n<defs>{head}{"".join(defs)}</defs>\n'
        + "\n".join(body) + "\n</svg>\n"
    )
