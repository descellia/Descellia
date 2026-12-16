"""Build the static SVG assets for the GitHub profile README.

Run from the repository root:
    pip install -r scripts/requirements.txt
    python scripts/build_assets.py

Outputs go to assets/. Dynamic assets (analytics, contribution garden) are
produced separately by scripts/generate_profile_assets.py in GitHub Actions.
"""

from __future__ import annotations

import math
import random

from brand import (
    BLUSH, CHAMPAGNE, CHARCOAL, DUSTY_ROSE, ESPRESSO, IVORY, MONO_STACK, MUTED_ROSE, PEARL,
    ROOT, ROSE_BROWN, SANS_STACK, SERIF_STACK, THEMES, flower, fonts_css, icon_path, sparkle,
    svg_doc, write,
)

ASSETS = ROOT / "assets"
# The profile uses one dark look in both GitHub themes. Add "light" to build light variants too.
BUILD_THEMES = ("light", "dark")

NAME = "Descellia Ng"
SUBTITLE = "Computer Science Student · Data & AI Enthusiast"
TAGLINE = "Exploring intelligence through code, data, and research."


# ---------------------------------------------------------------------------
# Shared pieces
# ---------------------------------------------------------------------------
def monogram_group(cx: float, cy: float, r: float, theme: str, reveal: bool = True) -> str:
    """DN monogram: double ring, blush disc, serif italic letters, tiny sparkle."""
    t = THEMES[theme]
    disc = BLUSH if theme == "light" else "#2A2225"
    ring = DUSTY_ROSE
    letters = ESPRESSO if theme == "light" else BLUSH
    circ = 2 * math.pi * (r + 7)
    cls_ring = ' class="mono-ring"' if reveal else ""
    cls_txt = ' class="mono-text"' if reveal else ""
    return f"""
<g>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{disc}"/>
  <circle cx="{cx}" cy="{cy}" r="{r - 4}" fill="none" stroke="{IVORY if theme == 'light' else '#403638'}" stroke-width="1"/>
  <circle{cls_ring} cx="{cx}" cy="{cy}" r="{r + 7}" fill="none" stroke="{ring}" stroke-width="1.1"
     stroke-dasharray="{circ:.1f}" stroke-dashoffset="0" transform="rotate(-90 {cx} {cy})"/>
  <text{cls_txt} x="{cx}" y="{cy + r * 0.36}" text-anchor="middle" font-family="{SERIF_STACK}"
     font-style="italic" font-weight="500" font-size="{r * 1.02:.1f}" fill="{letters}" letter-spacing="-1">DN</text>
  {sparkle(cx + r * 0.78, cy - r * 0.78, r * 0.2, DUSTY_ROSE if theme == 'light' else IVORY, 'tw tw1')}
</g>"""


def monogram_css(r: float) -> str:
    circ = 2 * math.pi * (r + 7)
    return f"""
.mono-ring {{ animation: draw 2.6s cubic-bezier(.65,0,.35,1) both; }}
.mono-text {{ animation: fadein 2.2s ease-out .5s both; }}
@keyframes draw {{ from {{ stroke-dashoffset: {circ:.1f}; }} to {{ stroke-dashoffset: 0; }} }}
@keyframes fadein {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
"""


TWINKLE_CSS = """
.tw { transform-box: fill-box; transform-origin: center; animation: twinkle 5s ease-in-out infinite; }
.tw1 { animation-duration: 4.6s; } .tw2 { animation-duration: 6.2s; animation-delay: -1.4s; }
.tw3 { animation-duration: 7.4s; animation-delay: -3s; } .tw4 { animation-duration: 5.4s; animation-delay: -2.2s; }
@keyframes twinkle { 0%, 100% { opacity: .95; transform: scale(1); } 50% { opacity: .35; transform: scale(.62) rotate(25deg); } }
"""


def constellation(nodes, edges, theme, prefix, base_delay=0.0, period=7.0, scale=1.0):
    """Minimal neural/graph constellation with sequential node activation and travelling signals."""
    t = THEMES[theme]
    out, css = [], []
    for k, (a, b) in enumerate(edges):
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 10 * scale
        d = f"M{x1},{y1} Q{mx},{my} {x2},{y2}"
        length = math.dist((x1, y1), (x2, y2)) * 1.05
        out.append(f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="{1 * scale:.2f}" opacity=".9"/>')
        cls = f"{prefix}s{k}"
        delay = base_delay + (k * period / max(len(edges), 1)) * 0.9
        out.append(
            f'<path class="{cls}" d="{d}" fill="none" stroke="{DUSTY_ROSE if theme == "light" else IVORY}" '
            f'stroke-width="{1.6 * scale:.2f}" stroke-linecap="round" stroke-dasharray="6 {length + 40:.0f}" '
            f'stroke-dashoffset="{length + 46:.0f}" opacity="0"/>'
        )
        css.append(
            f".{cls} {{ animation: {cls}k {period}s ease-in-out {-delay:.2f}s infinite; }}"
            f"@keyframes {cls}k {{ 0% {{ stroke-dashoffset: 6; opacity: 0; }} 6% {{ opacity: .95; }}"
            f" 30% {{ stroke-dashoffset: -{length:.0f}; opacity: .95; }} 34%, 100% {{ stroke-dashoffset: -{length:.0f}; opacity: 0; }} }}"
        )
    for k, (x, y) in enumerate(nodes):
        cls = f"{prefix}n{k}"
        r = (3.6 if k % 3 else 4.6) * scale
        out.append(f'<circle cx="{x}" cy="{y}" r="{r * 2.6:.1f}" fill="{t["glow"]}" opacity="{".55" if theme == "light" else ".10"}"/>')
        out.append(
            f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r:.1f}" fill="{t["node"]}" '
            f'stroke="{t["node_stroke"]}" stroke-width="{0.9 * scale:.2f}"/>'
        )
        delay = base_delay + k * period / max(len(nodes), 1)
        css.append(
            f".{cls} {{ transform-box: fill-box; transform-origin: center; animation: {cls}k {period}s ease-in-out {-delay:.2f}s infinite; }}"
            f"@keyframes {cls}k {{ 0%, 70%, 100% {{ transform: scale(1); }} 80% {{ transform: scale(1.45); fill: {IVORY}; }} }}"
        )
    return "\n".join(out), "\n".join(css)


def particles(n, box, theme, prefix, seed):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    out, css = [], []
    for k in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.uniform(1.1, 2.4)
        dur = rnd.uniform(8, 15)
        dy = rnd.uniform(18, 40)
        cls = f"{prefix}p{k}"
        fill = DUSTY_ROSE if theme == "light" else IVORY
        op = rnd.uniform(.35, .7) if theme == "light" else rnd.uniform(.25, .5)
        out.append(f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" opacity="{op:.2f}"/>')
        css.append(
            f".{cls} {{ animation: {cls}k {dur:.1f}s ease-in-out {-rnd.uniform(0, dur):.1f}s infinite alternate; }}"
            f"@keyframes {cls}k {{ from {{ transform: translate(0, 0); }} to {{ transform: translate({rnd.uniform(-10, 10):.0f}px, -{dy:.0f}px); }} }}"
        )
    return "\n".join(out), "\n".join(css)


def waves(width, y, theme, prefix, count=3, amp=14, stroke_w=1.2):
    """Seamless flowing lines: a 2x-wide sine path translated by one period."""
    t = THEMES[theme]
    out, css = [], []
    colors = [MUTED_ROSE, DUSTY_ROSE, IVORY] if theme == "light" else ["#5E4A4C", "#856565", "#C99A9A"]
    period = width / 2
    for k in range(count):
        a = amp * (1 - k * 0.22)
        yy = y + k * 11
        pts = []
        steps = 80
        for i in range(steps * 2 + 1):
            x = -period + i * (period * 3) / (steps * 2) - period * 0.0
            pts.append((x, yy + a * math.sin(2 * math.pi * x / period + k * 1.3)))
        d = "M" + " L".join(f"{x:.1f},{v:.1f}" for x, v in pts)
        cls = f"{prefix}w{k}"
        dur = 14 + k * 3
        op = [.9, .7, .8][k % 3] if theme == "light" else [.7, .55, .35][k % 3]
        out.append(f'<path class="{cls}" d="{d}" fill="none" stroke="{colors[k % 3]}" stroke-width="{stroke_w}" opacity="{op}"/>')
        direction = "" if k % 2 == 0 else "reverse"
        css.append(
            f".{cls} {{ animation: {cls}k {dur}s linear infinite {direction}; }}"
            f"@keyframes {cls}k {{ from {{ transform: translateX(0); }} to {{ transform: translateX({period:.1f}px); }} }}"
        )
    return "\n".join(out), "\n".join(css)


def orbs(specs, prefix):
    """Soft translucent orbs: (cx, cy, r, color, opacity, dur, dx, dy)."""
    defs, out, css = [], [], []
    for k, (cx, cy, r, color, op, dur, dx, dy) in enumerate(specs):
        gid = f"{prefix}og{k}"
        defs.append(
            f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        )
        cls = f"{prefix}o{k}"
        out.append(f'<circle class="{cls}" cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>')
        css.append(
            f".{cls} {{ animation: {cls}k {dur}s ease-in-out infinite alternate; }}"
            f"@keyframes {cls}k {{ from {{ transform: translate(0, 0) scale(1); }} to {{ transform: translate({dx}px, {dy}px) scale(1.06); }} }}"
        )
    return "".join(defs), "\n".join(out), "\n".join(css)


# ---------------------------------------------------------------------------
# Hero banner
# ---------------------------------------------------------------------------
def header(theme: str) -> str:
    W, H = 1000, 380
    t = THEMES[theme]
    light = theme == "light"
    if light:
        bg = f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PEARL}"/>' \
             f'<stop offset=".38" stop-color="{BLUSH}"/><stop offset=".72" stop-color="{IVORY}"/><stop offset="1" stop-color="{PEARL}"/></linearGradient>'
        orb_specs = [
            (840, 70, 260, BLUSH, .95, 22, -40, 24), (150, 330, 280, IVORY, 1, 25, 36, -20),
            (560, 380, 200, MUTED_ROSE, .35, 19, -30, -16), (300, 40, 160, "#FFFFFF", .8, 17, 24, 18),
        ]
        name_c, sub_c, tag_c = CHARCOAL, ESPRESSO, ROSE_BROWN
        border = "#F0DEDA"
    else:
        bg = '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#161B22"/>' \
             '<stop offset=".5" stop-color="#1D181B"/><stop offset="1" stop-color="#161B22"/></linearGradient>'
        orb_specs = [
            (840, 70, 260, BLUSH, .16, 22, -40, 24), (150, 330, 280, IVORY, .12, 25, 36, -20),
            (560, 380, 200, MUTED_ROSE, .10, 19, -30, -16),
        ]
        name_c, sub_c, tag_c = "#FFF8F5", "#D8CACA", BLUSH
        border = "#403638"

    odefs, obody, ocss = orbs(orb_specs, "h")
    # constellations kept in the corners, away from the text block
    left_nodes = [(48, 92), (104, 58), (150, 120), (92, 150), (176, 66), (40, 196)]
    left_edges = [(0, 1), (1, 2), (0, 3), (3, 2), (1, 4), (4, 2), (0, 5), (5, 3)]
    right_nodes = [(952, 300), (896, 334), (850, 286), (912, 248), (820, 340), (960, 212)]
    right_edges = [(0, 1), (1, 2), (0, 3), (3, 2), (1, 4), (4, 2), (0, 5), (5, 3)]
    lnet, lcss = constellation(left_nodes, left_edges, theme, "l", 0, 8)
    rnet, rcss = constellation(right_nodes, right_edges, theme, "r", 3.5, 9)
    wav, wcss = waves(W, 352, theme, "h", count=3, amp=10)
    par, pcss = particles(14, (200, 40, 800, 340), theme, "h", 7)
    spark_fill = DUSTY_ROSE if light else IVORY
    sparks = "".join([
        sparkle(232, 96, 9, spark_fill, "tw tw2"), sparkle(770, 112, 7, spark_fill, "tw tw3"),
        sparkle(706, 316, 8, spark_fill, "tw tw4"), sparkle(286, 300, 6, spark_fill, "tw tw1"),
        sparkle(880, 150, 5, spark_fill, "tw tw2"),
    ])
    ornament = f"""
<g opacity=".95">
  <line x1="414" y1="213" x2="486" y2="213" stroke="url(#fadeL)" stroke-width="1.2"/>
  <line x1="514" y1="213" x2="586" y2="213" stroke="url(#fadeR)" stroke-width="1.2"/>
  {sparkle(500, 213, 6.5, DUSTY_ROSE if light else BLUSH, 'tw tw1')}
</g>"""
    css = fonts_css({
        "serif-semibold": NAME,
        "serif-italic": TAGLINE + "DN",
        "sans": SUBTITLE,
    }) + monogram_css(30) + TWINKLE_CSS + ocss + lcss + rcss + wcss + pcss
    body = f"""
<defs>
  {bg}{odefs}
  <linearGradient id="fadeL" gradientUnits="userSpaceOnUse" x1="414" y1="0" x2="486" y2="0"><stop offset="0" stop-color="{DUSTY_ROSE}" stop-opacity="0"/><stop offset="1" stop-color="{DUSTY_ROSE}"/></linearGradient>
  <linearGradient id="fadeR" gradientUnits="userSpaceOnUse" x1="514" y1="0" x2="586" y2="0"><stop offset="0" stop-color="{DUSTY_ROSE}"/><stop offset="1" stop-color="{DUSTY_ROSE}" stop-opacity="0"/></linearGradient>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  {obody}
  {wav}
  {lnet}
  {rnet}
  {par}
  {sparks}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="28" fill="none" stroke="{border}"/>
{monogram_group(500, 82, 30, theme)}
<text x="500" y="186" text-anchor="middle" font-family="{SERIF_STACK}" font-weight="600" font-size="92" fill="{name_c}" letter-spacing=".5">{NAME}</text>
{ornament}
<text x="500" y="256" text-anchor="middle" font-family="{SANS_STACK}" font-weight="500" font-size="24.5" fill="{sub_c}" letter-spacing=".2">{SUBTITLE.replace('&', '&amp;')}</text>
<text x="500" y="304" text-anchor="middle" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="29" fill="{tag_c}">{TAGLINE}</text>
"""
    return svg_doc(W, H, f"{NAME}, {SUBTITLE}",
                   f"Animated banner with the DN monogram, the name {NAME}, the subtitle {SUBTITLE}, "
                   f"and the tagline: {TAGLINE}", body, css)


# ---------------------------------------------------------------------------
# Monogram
# ---------------------------------------------------------------------------
def monogram() -> str:
    W = H = 240
    body = f"""
<defs><radialGradient id="halo"><stop offset="0" stop-color="{IVORY}"/><stop offset="1" stop-color="{IVORY}" stop-opacity="0"/></radialGradient></defs>
<circle cx="120" cy="120" r="118" fill="url(#halo)"/>
{monogram_group(120, 120, 78, 'light')}
"""
    css = fonts_css({"serif-italic": "DN"}) + monogram_css(78) + TWINKLE_CSS
    return svg_doc(W, H, "DN monogram", "Personal monogram of Descellia Ng: the letters D and N in an italic serif inside a blush pink circle.", body, css)


# ---------------------------------------------------------------------------
# Typing introduction
# ---------------------------------------------------------------------------
TYPING_LINES = [
    "Learning how machines learn.",
    "Researching graph neural networks.",
    "Evaluating large language models.",
    "Building reliable AI systems.",
]


def typing(theme: str) -> str:
    W, H = 760, 60
    size = 22
    cw = size * 0.6  # JetBrains Mono advance width is 600/1000 em
    color = ROSE_BROWN if theme == "light" else BLUSH
    cursor_c = DUSTY_ROSE if theme == "light" else IVORY
    type_s, hold_s, erase_s, gap_s = 1.7, 2.3, 0.7, 0.3
    slot = type_s + hold_s + erase_s + gap_s
    total = slot * len(TYPING_LINES)
    parts, css = [], []
    defs = []
    for i, line in enumerate(TYPING_LINES):
        n = len(line)
        tw = n * cw
        x0 = (W - tw) / 2
        y = 39
        p0 = i * slot / total * 100
        p1 = (i * slot + type_s) / total * 100
        p2 = (i * slot + type_s + hold_s) / total * 100
        p3 = (i * slot + type_s + hold_s + erase_s) / total * 100
        defs.append(f'<clipPath id="c{i}"><rect class="r{i}" x="{x0:.1f}" y="6" width="{tw:.1f}" height="46"/></clipPath>')
        first = i == 0
        parts.append(
            f'<g class="g{i}"{"" if first else " opacity=\"0\""}><text clip-path="url(#c{i})" x="{x0:.1f}" y="{y}" '
            f'font-family="{MONO_STACK}" font-size="{size}" fill="{color}" xml:space="preserve">{line}</text>'
            f'<rect class="k{i}" x="{x0 + tw + 3:.1f}" y="17" width="2" height="27" rx="1" fill="{cursor_c}"/></g>'
        )
        # reveal: scaleX of clip rect in character steps; the cursor follows with the same steps
        css.append(f"""
.r{i} {{ transform-box: fill-box; transform-origin: left center; animation: r{i}k {total:.2f}s infinite; }}
@keyframes r{i}k {{
  0% {{ transform: scaleX(0); animation-timing-function: steps({n}, end); }}
  {p0:.3f}% {{ transform: scaleX(0); animation-timing-function: steps({n}, end); }}
  {p1:.3f}% {{ transform: scaleX(1); }}
  {p2:.3f}% {{ transform: scaleX(1); animation-timing-function: steps({n}, end); }}
  {p3:.3f}% {{ transform: scaleX(0); }}
  100% {{ transform: scaleX(0); }}
}}
.g{i} {{ animation: g{i}k {total:.2f}s infinite; }}
@keyframes g{i}k {{ 0%, {max(p0 - .01, 0):.3f}% {{ opacity: 0; }} {p0:.3f}%, {p3:.3f}% {{ opacity: 1; }} {p3 + .01:.3f}%, 100% {{ opacity: 0; }} }}
.k{i} {{ animation: k{i}k {total:.2f}s infinite, blink 1s step-end infinite; }}
@keyframes k{i}k {{
  0% {{ transform: translateX(-{tw:.1f}px); animation-timing-function: steps({n}, end); }}
  {p0:.3f}% {{ transform: translateX(-{tw:.1f}px); animation-timing-function: steps({n}, end); }}
  {p1:.3f}% {{ transform: translateX(0); }}
  {p2:.3f}% {{ transform: translateX(0); animation-timing-function: steps({n}, end); }}
  {p3:.3f}% {{ transform: translateX(-{tw:.1f}px); }}
  100% {{ transform: translateX(-{tw:.1f}px); }}
}}""")
    css.append("@keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }")
    style = fonts_css({"mono": "".join(TYPING_LINES)}) + "\n".join(css)
    body = "<defs>" + "".join(defs) + "</defs>\n" + "\n".join(parts)
    if theme == "dark":  # own background so it stays readable on any page color
        body = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="30" fill="#161B22" stroke="#403638"/>\n' + body
    return svg_doc(W, H, "Typing introduction", "Rotating lines: " + " ".join(TYPING_LINES), body, style)


# ---------------------------------------------------------------------------
# Divider
# ---------------------------------------------------------------------------
def divider() -> str:
    W, H = 1000, 48
    cy = 24
    body = f"""
<defs>
  <linearGradient id="dl" x1="0" x2="1"><stop offset="0" stop-color="{MUTED_ROSE}" stop-opacity="0"/><stop offset=".7" stop-color="{MUTED_ROSE}"/><stop offset="1" stop-color="{DUSTY_ROSE}"/></linearGradient>
  <linearGradient id="dr" x1="0" x2="1"><stop offset="0" stop-color="{DUSTY_ROSE}"/><stop offset=".3" stop-color="{MUTED_ROSE}"/><stop offset="1" stop-color="{MUTED_ROSE}" stop-opacity="0"/></linearGradient>
  <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="{IVORY}" stop-opacity="0"/><stop offset=".5" stop-color="{IVORY}"/><stop offset="1" stop-color="{IVORY}" stop-opacity="0"/></linearGradient>
</defs>
<path d="M120,{cy} C300,{cy - 7} 380,{cy + 7} 468,{cy}" fill="none" stroke="url(#dl)" stroke-width="1.3"/>
<path d="M532,{cy} C620,{cy - 7} 700,{cy + 7} 880,{cy}" fill="none" stroke="url(#dr)" stroke-width="1.3"/>
<rect class="shine" x="120" y="{cy - 2}" width="80" height="4" fill="url(#shine)" opacity=".9"/>
<circle cx="478" cy="{cy}" r="2" fill="{DUSTY_ROSE}"/><circle cx="522" cy="{cy}" r="2" fill="{DUSTY_ROSE}"/>
{flower(500, cy, 11, BLUSH, IVORY, 'fl', stroke=DUSTY_ROSE)}
"""
    css = """
.fl { transform-box: fill-box; transform-origin: center; animation: spin 24s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.shine { animation: shine 7s ease-in-out infinite; }
@keyframes shine { 0% { transform: translateX(0); opacity: 0; } 15% { opacity: .9; } 45% { transform: translateX(270px); opacity: 0; } 55% { transform: translateX(412px); opacity: 0; } 70% { opacity: .9; } 100% { transform: translateX(680px); opacity: 0; } }
"""
    return svg_doc(W, H, "Section divider", "", body, css, decorative=True)


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
FOOTER_TEXT = "Thank you for stopping by."
SIGNATURE = "Descellia Ng"


def sprig(x, y, s, theme, cls, flip=False):
    stem = MUTED_ROSE if theme == "light" else "#856565"
    leaf = CHAMPAGNE if theme == "light" else "#403638"
    sx = -1 if flip else 1
    g = [f'<path d="M0,0 C{8},-18 {4},-36 {14},-52" fill="none" stroke="{stem}" stroke-width="1.2"/>']
    for (lx, ly, rot) in [(4, -16, -35), (8, -32, 35), (10, -44, -30)]:
        g.append(f'<ellipse cx="{lx}" cy="{ly}" rx="6" ry="2.6" fill="{leaf}" stroke="{stem}" stroke-width=".7" transform="rotate({rot} {lx} {ly})"/>')
    g.append(flower(14, -55, 7, BLUSH, IVORY, stroke=DUSTY_ROSE))
    return f'<g transform="translate({x} {y}) scale({sx * s} {s})"><g class="{cls}">' + "".join(g) + "</g></g>"


def footer(theme: str) -> str:
    W, H = 1000, 230
    light = theme == "light"
    t = THEMES[theme]
    if light:
        bg = f'<linearGradient id="fbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>' \
             f'<stop offset=".45" stop-color="{BLUSH}" stop-opacity=".55"/><stop offset="1" stop-color="{IVORY}"/></linearGradient>'
        msg_c, sig_c = ROSE_BROWN, ESPRESSO
    else:
        bg = '<linearGradient id="fbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#161B22"/>' \
             '<stop offset=".5" stop-color="#1D181B" stop-opacity=".9"/><stop offset="1" stop-color="#161B22"/></linearGradient>'
        msg_c, sig_c = BLUSH, "#FFF8F5"
    wav, wcss = waves(W, 194, theme, "f", count=3, amp=7)
    par, pcss = particles(10, (120, 30, 880, 110), theme, "f", 11)
    spark_fill = DUSTY_ROSE if light else IVORY
    sparks = sparkle(300, 70, 7, spark_fill, "tw tw2") + sparkle(706, 92, 6, spark_fill, "tw tw3") + sparkle(820, 46, 4.5, spark_fill, "tw tw4")
    css = fonts_css({"serif-italic": FOOTER_TEXT + SIGNATURE + "DN"}) + TWINKLE_CSS + wcss + pcss + """
.sw1, .sw2 { transform-box: fill-box; transform-origin: bottom center; animation: sway 9s ease-in-out infinite alternate; }
.sw2 { animation-duration: 11s; animation-delay: -4s; }
@keyframes sway { from { transform: rotate(-3deg); } to { transform: rotate(3deg); } }
.breathe { transform-box: fill-box; transform-origin: center; animation: breathe 8s ease-in-out infinite; }
@keyframes breathe { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.035); } }
"""
    body = f"""
<defs>{bg}<clipPath id="fc"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs>
<g clip-path="url(#fc)">
  {wav}
  {par}
  {sparks}
  {sprig(150, 205, 1.3, theme, 'sw1')}
  {sprig(850, 205, 1.3, theme, 'sw2', flip=True)}
</g>
<g class="breathe">{monogram_group(500, 64, 22, theme, reveal=False)}</g>
<text x="500" y="135" text-anchor="middle" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="30" fill="{msg_c}">{FOOTER_TEXT}</text>
<text x="500" y="172" text-anchor="middle" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="20" fill="{sig_c}" letter-spacing="2" opacity=".85">{SIGNATURE}</text>
"""
    return svg_doc(W, H, "Footer", f"Closing banner with the DN monogram and the message: {FOOTER_TEXT} Signed {SIGNATURE}.", body, css)


def build_core():
    for th in BUILD_THEMES:
        write(ASSETS / f"footer-{th}.svg", footer(th))
        write(ASSETS / f"header-{th}.svg", header_v2(th))
    write(ASSETS / "monogram.svg", monogram())
    write(ASSETS / "divider.svg", divider())



# ---------------------------------------------------------------------------
# Developer illustration
# ---------------------------------------------------------------------------
SKIN = "#F6DCCB"
SKIN_SHADE = "#EBC3AE"
HAIR = "#2E2322"
HAIR_HI = "#4A3836"
SWEATER = "#F7D3D1"
SWEATER_SHADE = "#EDBDBB"
TROUSERS = "#5C4B4B"


def developer(theme: str) -> str:
    W, H = 560, 460
    light = theme == "light"
    bg_a, bg_b = (PEARL, IVORY) if light else ("#171A20", "#1F1A1D")
    wall_glow = IVORY if light else "#FFF4DE"
    win_fill = IVORY if light else "#221D20"
    win_line = MUTED_ROSE if light else "#4A3D40"
    desk = "#EAD3CF" if light else "#3A3033"
    desk_edge = "#DCC0BB" if light else "#2E2629"
    chair = MUTED_ROSE if light else "#4A3D40"
    laptop = "#DCD1CD" if light else "#8F8380"
    laptop_edge = "#C9BAB5" if light else "#6F6462"
    screen = "#3B3033"
    floor = "#F0DEDA" if light else "#2A2326"
    con, con_css = constellation(
        [(372, 74), (420, 52), (468, 92), (430, 128), (500, 140)],
        [(0, 1), (1, 2), (0, 3), (3, 2), (2, 4)], theme, "d", 0, 8, scale=0.8)
    par, pcss = particles(9, (240, 60, 540, 260), theme, "d", 5)

    # screen geometry (perspective parallelogram) and code lines
    bl, br, tr, tl = (268, 323), (350, 323), (362, 247), (292, 241)

    def lerp(p, q, u):
        return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)

    code = []
    widths = [.55, .78, .42, .66, .3, .7, .5]
    colors = [BLUSH, IVORY, DUSTY_ROSE, BLUSH, IVORY, MUTED_ROSE, BLUSH]
    for i, w in enumerate(widths):
        v = 0.16 + i * 0.11
        left, right = lerp(tl, bl, v), lerp(tr, br, v)
        indent = 0.12 if i in (2, 3, 5) else 0.06
        a = lerp(left, right, indent)
        b = lerp(left, right, indent + w * 0.8)
        code.append(f'<line class="cl cl{i}" x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                    f'stroke="{colors[i]}" stroke-width="3" stroke-linecap="round"/>')
    code_css = "\n".join(
        f".cl{i} {{ animation: code 7s ease-in-out {-7 + i * 0.55:.2f}s infinite; }}" for i in range(len(widths)))

    body = f"""
<defs>
  <linearGradient id="dbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg_a}"/><stop offset="1" stop-color="{bg_b}"/></linearGradient>
  <radialGradient id="dorb"><stop offset="0" stop-color="{BLUSH}" stop-opacity="{'.55' if light else '.14'}"/><stop offset="1" stop-color="{BLUSH}" stop-opacity="0"/></radialGradient>
  <radialGradient id="wglow"><stop offset="0" stop-color="{wall_glow}" stop-opacity="{'1' if light else '.22'}"/><stop offset="1" stop-color="{wall_glow}" stop-opacity="0"/></radialGradient>
  <radialGradient id="sglow"><stop offset="0" stop-color="{IVORY}" stop-opacity=".55"/><stop offset="1" stop-color="{IVORY}" stop-opacity="0"/></radialGradient>
  <clipPath id="dc"><rect width="{W}" height="{H}" rx="28"/></clipPath>
</defs>
<g clip-path="url(#dc)">
  <circle class="amb" cx="470" cy="70" r="190" fill="url(#dorb)"/>
  <circle class="amb2" cx="120" cy="150" r="150" fill="url(#wglow)"/>
  <!-- window -->
  <path d="M58,262 L58,118 A62,62 0 0 1 182,118 L182,262 Z" fill="{win_fill}" stroke="{win_line}" stroke-width="2"/>
  <line x1="120" y1="58" x2="120" y2="262" stroke="{win_line}" stroke-width="1.5"/>
  <line x1="58" y1="170" x2="182" y2="170" stroke="{win_line}" stroke-width="1.5"/>
  {sparkle(96, 118, 6, DUSTY_ROSE if light else IVORY, 'tw tw2')}
  {sparkle(150, 210, 4.5, DUSTY_ROSE if light else IVORY, 'tw tw3')}
  {con}
  {par}
  <rect x="0" y="420" width="{W}" height="40" fill="{floor}" opacity=".7"/>
  <!-- chair -->
  <rect x="116" y="214" width="30" height="136" rx="14" fill="{chair}"/>
  <rect x="112" y="336" width="98" height="12" rx="6" fill="{chair}"/>
  <rect x="150" y="348" width="6" height="74" rx="3" fill="{desk_edge}"/>
  <!-- legs -->
  <path d="M150,330 C176,330 212,334 230,346 L236,356 C228,362 212,358 196,352 L150,346 Z" fill="{TROUSERS}"/>
  <path d="M218,346 C226,372 228,398 226,418 L238,418 C242,396 240,370 236,350 Z" fill="{TROUSERS}"/>
  <path d="M224,416 L248,416 Q254,422 248,424 L222,424 Z" fill="{ESPRESSO}"/>
  <!-- torso -->
  <path d="M146,262 Q146,228 176,222 L196,222 Q216,228 220,256 L218,336 L146,336 Z" fill="{SWEATER}"/>
  <path d="M146,262 Q146,236 162,226 Q156,262 158,336 L146,336 Z" fill="{SWEATER_SHADE}" opacity=".8"/>
  <rect x="177" y="204" width="17" height="24" rx="7" fill="{SKIN_SHADE}"/>
  <path d="M174,222 L186,236 L198,222 Z" fill="{IVORY}" stroke="{MUTED_ROSE}" stroke-width=".8"/>
  <g transform="translate(1 9)">
  <!-- hair (back) -->
  <path d="M188,132 C158,130 140,160 142,198 C144,244 134,282 140,318 L176,320 C170,284 170,240 174,206 C176,186 180,170 190,162 Z" fill="{HAIR}"/>
  <!-- face -->
  <ellipse cx="193" cy="172" rx="27" ry="32" fill="{SKIN}"/>
  <ellipse cx="207" cy="187" rx="6" ry="3.4" fill="#F2B6B1" opacity=".55"/>
  <g class="blink"><ellipse cx="205" cy="174" rx="2.5" ry="3.1" fill="{HAIR}"/></g>
  <path d="M200,169.5 Q205,167.5 210,170" fill="none" stroke="{HAIR}" stroke-width="1.1" stroke-linecap="round"/>
  <path d="M199,162 Q205,158.5 212,161.5" fill="none" stroke="{HAIR_HI}" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M217,176 Q221,183 216,186" fill="none" stroke="{SKIN_SHADE}" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M206,195 Q211,198 215,194" fill="none" stroke="#C98282" stroke-width="1.6" stroke-linecap="round"/>
  <!-- glasses: thin rose-gold frames -->
  <circle cx="205" cy="174" r="8.6" fill="none" stroke="#C9A08F" stroke-width="1.2"/>
  <path d="M213.6,173 Q216,171 218,172" fill="none" stroke="#C9A08F" stroke-width="1.2"/>
  <path d="M196.4,173 L176,170" fill="none" stroke="#C9A08F" stroke-width="1.1"/>
  <!-- hair (top, fringe) -->
  <path d="M166,176 C160,142 184,126 206,134 C222,140 227,156 222,168 C214,156 200,149 188,152 C178,155 171,164 170,180 Z" fill="{HAIR}"/>
  <path d="M174,150 C184,138 200,136 212,142" fill="none" stroke="{HAIR_HI}" stroke-width="1.4" opacity=".8"/>
  </g>
  <!-- desk -->
  <rect x="160" y="330" width="380" height="12" rx="4" fill="{desk}"/>
  <rect x="172" y="342" width="356" height="6" fill="{desk_edge}"/>
  <rect x="188" y="348" width="7" height="74" rx="3" fill="{desk_edge}"/>
  <rect x="506" y="348" width="7" height="74" rx="3" fill="{desk_edge}"/>
  <!-- laptop -->
  <ellipse class="glow" cx="300" cy="285" rx="80" ry="60" fill="url(#sglow)"/>
  <polygon points="{bl[0]},{bl[1]} {br[0]},{br[1]} {tr[0]},{tr[1]} {tl[0]},{tl[1]}" fill="{screen}" stroke="{laptop_edge}" stroke-width="3" stroke-linejoin="round"/>
  {''.join(code)}
  <polygon points="244,330 366,330 358,323 252,323" fill="{laptop}" stroke="{laptop_edge}" stroke-width="1"/>
  <!-- arm and hand (typing) -->
  <g class="typing">
    <path d="M204,240 C222,262 224,290 232,306 C244,318 258,322 272,322" fill="none" stroke="{SWEATER_SHADE}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M204,240 C222,262 224,290 232,306 C244,318 258,322 270,322" fill="none" stroke="{SWEATER}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>
    <ellipse cx="280" cy="322" rx="8" ry="4.4" fill="{SKIN}"/>
  </g>
  <!-- notebook, coffee -->
  <rect x="404" y="324" width="64" height="6" rx="2" fill="{MUTED_ROSE}"/>
  <rect x="408" y="319" width="58" height="5" rx="2" fill="{IVORY}" stroke="{MUTED_ROSE}" stroke-width=".8"/>
  <path d="M424,293 L448,293 L446,318 Q445,320 443,320 L429,320 Q427,320 426,318 Z" fill="{IVORY}" stroke="{DUSTY_ROSE}" stroke-width="1.2"/>
  <path d="M447,298 Q457,299 456,307 Q455,313 446,312" fill="none" stroke="{DUSTY_ROSE}" stroke-width="1.6"/>
  <ellipse cx="436" cy="294" rx="11.5" ry="2.4" fill="#A5847A"/>
  <path class="steam s1" d="M430,286 C426,278 434,272 430,262" fill="none" stroke="{DUSTY_ROSE}" stroke-width="1.6" stroke-linecap="round"/>
  <path class="steam s2" d="M438,286 C434,277 442,271 438,258" fill="none" stroke="{DUSTY_ROSE}" stroke-width="1.6" stroke-linecap="round"/>
  <path class="steam s3" d="M445,286 C441,279 448,274 445,266" fill="none" stroke="{DUSTY_ROSE}" stroke-width="1.4" stroke-linecap="round"/>
  <!-- flowers -->
  <g class="vase">
    <path d="M500,330 C484,330 484,306 494,300 L506,300 C516,306 516,330 500,330 Z" fill="{CHAMPAGNE}" stroke="{DUSTY_ROSE}" stroke-width="1.2"/>
    <path d="M498,300 C494,282 486,270 482,256" fill="none" stroke="{MUTED_ROSE if light else '#856565'}" stroke-width="1.4"/>
    <path d="M502,300 C504,280 512,266 518,252" fill="none" stroke="{MUTED_ROSE if light else '#856565'}" stroke-width="1.4"/>
    <path d="M500,300 C500,286 499,274 500,264" fill="none" stroke="{MUTED_ROSE if light else '#856565'}" stroke-width="1.4"/>
    <ellipse cx="490" cy="282" rx="6" ry="2.6" fill="{CHAMPAGNE}" stroke="{MUTED_ROSE}" stroke-width=".7" transform="rotate(-40 490 282)"/>
    {flower(482, 252, 9, BLUSH, IVORY, stroke=DUSTY_ROSE)}
    {flower(518, 248, 8, BLUSH, IVORY, stroke=DUSTY_ROSE)}
    {flower(500, 260, 6.5, IVORY, BLUSH, stroke=DUSTY_ROSE)}
  </g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="28" fill="none" stroke="{THEMES[theme]['border']}"/>
"""
    css = TWINKLE_CSS + con_css + pcss + code_css + """
.blink { transform-box: fill-box; transform-origin: center; animation: blink 6s infinite; }
@keyframes blink { 0%, 46%, 50%, 100% { transform: scaleY(1); } 48% { transform: scaleY(.1); } }
.typing { animation: typing 1.6s ease-in-out infinite; }
@keyframes typing { 0%, 100% { transform: translate(0, 0); } 25% { transform: translate(.8px, -1.6px); } 50% { transform: translate(0, 0); } 75% { transform: translate(-.6px, -1px); } }
.cl { opacity: .95; }
@keyframes code { 0%, 8% { opacity: .15; } 18%, 80% { opacity: .95; } 92%, 100% { opacity: .15; } }
.steam { opacity: .55; animation: steam 4.5s ease-out infinite; }
.s2 { animation-delay: -1.5s; } .s3 { animation-delay: -3s; }
@keyframes steam { 0% { transform: translateY(6px); opacity: 0; } 30% { opacity: .65; } 100% { transform: translateY(-12px); opacity: 0; } }
.vase { transform-box: fill-box; transform-origin: bottom center; animation: sway 9s ease-in-out infinite alternate; }
@keyframes sway { from { transform: rotate(-1.5deg); } to { transform: rotate(1.5deg); } }
.glow { animation: glow 6s ease-in-out infinite; }
@keyframes glow { 0%, 100% { opacity: .55; } 50% { opacity: 1; } }
.amb, .amb2 { animation: amb 14s ease-in-out infinite alternate; }
.amb2 { animation-duration: 18s; }
@keyframes amb { from { opacity: .75; } to { opacity: 1; } }
"""
    return svg_doc(W, H, "Illustration of Descellia at her desk",
                   "A woman with long dark hair, round glasses and a blush pink sweater types on a laptop "
                   "at a minimalist desk with a coffee cup, a notebook and a small vase of flowers, "
                   "next to an arched window.", body, css)


def build_developer():
    for th in BUILD_THEMES:
        write(ASSETS / f"developer-{th}.svg", developer(th))



# ---------------------------------------------------------------------------
# Card helpers
# ---------------------------------------------------------------------------
def card(W, H, theme, inner, cid, rx=24):
    light = theme == "light"
    a, b = (PEARL, IVORY) if light else ("#161B22", "#1E1A1D")
    return f"""
<defs>
  <linearGradient id="{cid}g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
  <radialGradient id="{cid}o"><stop offset="0" stop-color="{BLUSH}" stop-opacity="{'.55' if light else '.12'}"/><stop offset="1" stop-color="{BLUSH}" stop-opacity="0"/></radialGradient>
  <clipPath id="{cid}c"><rect width="{W}" height="{H}" rx="{rx}"/></clipPath>
</defs>
<g clip-path="url(#{cid}c)">
  <circle cx="{W * .86:.0f}" cy="{H * .12:.0f}" r="{max(W, H) * .42:.0f}" fill="url(#{cid}o)"/>
  {inner}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{rx}" fill="none" stroke="{THEMES[theme]['border']}"/>
"""


# ---------------------------------------------------------------------------
# Neural network (Research & Interests)
# ---------------------------------------------------------------------------
def neural_network(theme: str) -> str:
    W, H = 1000, 250
    layers = [3, 5, 6, 5, 2]
    xs = [150, 320, 500, 680, 850]
    nodes, idx = [], []
    for li, n in enumerate(layers):
        ids = []
        for k in range(n):
            y = H / 2 + (k - (n - 1) / 2) * 36
            ids.append(len(nodes)); nodes.append((xs[li], round(y, 1)))
        idx.append(ids)
    rnd = random.Random(3)
    edges = []
    for li in range(len(layers) - 1):
        for a in idx[li]:
            for b in idx[li + 1]:
                if rnd.random() < 0.55:
                    edges.append((a, b))
    net, ncss = constellation(nodes, edges, theme, "nn", 0, 10)
    par, pcss = particles(12, (60, 30, 940, 220), theme, "nn", 21)
    inner = net + par + sparkle(70, 60, 7, DUSTY_ROSE if theme == "light" else IVORY, "tw tw2") + \
        sparkle(940, 200, 6, DUSTY_ROSE if theme == "light" else IVORY, "tw tw3")
    return svg_doc(W, H, "Decorative neural network",
                   "A decorative, abstract network of nodes with signals moving between layers. "
                   "It illustrates research interests and is not a diagram of a specific model.",
                   card(W, H, theme, inner, "nn"), TWINKLE_CSS + ncss + pcss)


# ---------------------------------------------------------------------------
# Journey timeline
# ---------------------------------------------------------------------------
JOURNEY = [
    ("Computer Science", "Universitas Multimedia Nusantara", "Undergraduate studies, expected to graduate in 2027"),
    ("Web development projects", "Laravel, PHP, JavaScript", "Koffnes Cafe, Todora, and Seat Management"),
    ("MDM Data Analyst Intern", "Kawan Lama Group", "Vendor data enrichment and KBLI classification with RAG"),
    ("LLM & Data Evaluation Intern", "AI Rudder", "Conversation QC, root cause analysis, and LLM-as-a-Judge"),
    ("Undergraduate thesis", "Graph neural networks", "GATv2 for IGD risk classification, in progress"),
]


def journey(theme: str) -> str:
    W = 700
    row = 108
    top = 44
    H = top + row * len(JOURNEY) - 18
    t = THEMES[theme]
    light = theme == "light"
    title_c = CHARCOAL if light else "#FFF8F5"
    org_c = ROSE_BROWN if light else BLUSH
    desc_c = ESPRESSO if light else "#D8CACA"
    x = 40
    y0, y1 = top + 10, top + row * (len(JOURNEY) - 1) + 10
    items, css = [], []
    for i, (title, org, desc) in enumerate(JOURNEY):
        y = top + i * row
        last = i == len(JOURNEY) - 1
        items.append(f"""
<g class="j{i}">
  <circle cx="{x}" cy="{y + 10}" r="{13 if last else 11}" fill="{IVORY if light else '#2A2225'}" stroke="{DUSTY_ROSE}" stroke-width="1.4"/>
  <circle class="{'pulse' if last else ''}" cx="{x}" cy="{y + 10}" r="5" fill="{BLUSH if light else BLUSH}" stroke="{DUSTY_ROSE}" stroke-width="1"/>
  <text x="{x + 34}" y="{y + 18}" font-family="{SANS_STACK}" font-weight="700" font-size="26" fill="{title_c}">{title.replace('&', '&amp;')}</text>
  <text x="{x + 34}" y="{y + 49}" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="24" fill="{org_c}">{org}</text>
  <text x="{x + 34}" y="{y + 76}" font-family="{SANS_STACK}" font-weight="500" font-size="18" fill="{desc_c}">{desc}</text>
</g>""")
    lines = f"""
<defs><linearGradient id="jl" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}"><stop offset="0" stop-color="{MUTED_ROSE}"/><stop offset=".5" stop-color="{DUSTY_ROSE}"/><stop offset="1" stop-color="{MUTED_ROSE if light else BLUSH}"/></linearGradient></defs>
<line class="jline" x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="url(#jl)" stroke-width="2.4" stroke-dasharray="{y1 - y0}" stroke-dashoffset="0"/>"""
    style = fonts_css({
        "sans-bold": "".join(j[0] for j in JOURNEY),
        "serif-italic": "".join(j[1] for j in JOURNEY),
        "sans": "".join(j[2] for j in JOURNEY),
    }) + "\n".join(css) + f"""
.jline {{ animation: jdraw 2.2s ease-in-out both; }}
@keyframes jdraw {{ from {{ stroke-dashoffset: {y1 - y0}; }} to {{ stroke-dashoffset: 0; }} }}
.pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 3.2s ease-in-out infinite; }}
@keyframes pulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.5); }} }}
"""
    desc = "; ".join(f"{a}, {b}: {c}" for a, b, c in JOURNEY)
    content = lines + "".join(items)
    if theme == "dark":  # dark card so the timeline reads on light and dark pages
        content = card(W + 40, H + 30, theme, f'<g transform="translate(20 14)">{content}</g>', "jc")
        W, H = W + 40, H + 30
    return svg_doc(W, H, "My journey", desc, content, style)


# ---------------------------------------------------------------------------
# Project covers
# ---------------------------------------------------------------------------
def cover_frame(theme, label, inner, cid, extra_css=""):
    W, H = 480, 240
    light = theme == "light"
    tag_c = ROSE_BROWN if light else BLUSH
    lab = f"""
<rect x="20" y="18" width="{len(label) * 8.4 + 24:.0f}" height="26" rx="13" fill="{IVORY if light else '#2A2225'}" stroke="{THEMES[theme]['border']}"/>
<text x="32" y="36" font-family="{MONO_STACK}" font-size="14" fill="{tag_c}">{label}</text>"""
    return W, H, card(W, H, theme, inner + lab, cid), fonts_css({"mono": label}) + TWINKLE_CSS + extra_css


def cover_gatv2(theme):
    light = theme == "light"
    rnd = random.Random(8)
    center = (262, 138)
    pts = [(262, 138)]
    for k in range(9):
        ang = k / 9 * 2 * math.pi + rnd.uniform(-.2, .2)
        rr = rnd.uniform(62, 96)
        pts.append((round(262 + rr * math.cos(ang) * 1.45, 1), round(138 + rr * math.sin(ang) * .85, 1)))
    out, css = [], []
    line_c = MUTED_ROSE if light else "#5E4A4C"
    for k in range(1, len(pts)):
        w = rnd.choice([1, 1.6, 2.4, 3.2])
        out.append(f'<line x1="{center[0]}" y1="{center[1]}" x2="{pts[k][0]}" y2="{pts[k][1]}" stroke="{line_c}" stroke-width="{w}" stroke-linecap="round"/>')
        out.append(f'<line class="att a{k}" x1="{center[0]}" y1="{center[1]}" x2="{pts[k][0]}" y2="{pts[k][1]}" stroke="{DUSTY_ROSE if light else BLUSH}" stroke-width="{w + 1.2}" stroke-linecap="round" opacity="0"/>')
        css.append(f".a{k} {{ animation: att 6s ease-in-out {-(k * 0.62):.2f}s infinite; }}")
    for k in range(1, len(pts)):
        j = k % (len(pts) - 1) + 1
        out.append(f'<line x1="{pts[k][0]}" y1="{pts[k][1]}" x2="{pts[j][0]}" y2="{pts[j][1]}" stroke="{line_c}" stroke-width=".9" opacity=".7"/>')
    for k, (x, y) in enumerate(pts):
        r = 11 if k == 0 else 6.5
        out.append(f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="{IVORY}" opacity="{".7" if light else ".08"}"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{BLUSH}" stroke="{DUSTY_ROSE}" stroke-width="1.2"/>')
    css.append("@keyframes att { 0%, 100% { opacity: 0; } 12%, 30% { opacity: .9; } 45% { opacity: 0; } }")
    W, H, body, style = cover_frame(theme, "gnn · attention", "".join(out), "cg", "\n".join(css))
    return svg_doc(W, H, "GATv2 research cover", "Abstract graph where a center node attends to its neighbours with edges of different weights.", body, style)


def cover_judge(theme):
    light = theme == "light"
    bub_a = IVORY if light else "#2A2225"
    bub_b = BLUSH if light else "#3A2D31"
    line_c = MUTED_ROSE if light else "#856565"
    stroke = THEMES[theme]["border"]
    out = f"""
<rect x="40" y="70" width="190" height="46" rx="16" fill="{bub_a}" stroke="{stroke}"/>
<line x1="58" y1="88" x2="190" y2="88" stroke="{line_c}" stroke-width="5" stroke-linecap="round"/>
<line x1="58" y1="101" x2="150" y2="101" stroke="{line_c}" stroke-width="5" stroke-linecap="round" opacity=".6"/>
<rect x="76" y="128" width="200" height="46" rx="16" fill="{bub_b}" stroke="{stroke}"/>
<line x1="94" y1="146" x2="240" y2="146" stroke="{DUSTY_ROSE}" stroke-width="5" stroke-linecap="round"/>
<line x1="94" y1="159" x2="200" y2="159" stroke="{DUSTY_ROSE}" stroke-width="5" stroke-linecap="round" opacity=".6"/>
<rect x="40" y="186" width="150" height="36" rx="14" fill="{bub_a}" stroke="{stroke}"/>
<line x1="58" y1="204" x2="160" y2="204" stroke="{line_c}" stroke-width="5" stroke-linecap="round"/>
<rect x="306" y="66" width="140" height="150" rx="18" fill="{IVORY if light else '#221C1F'}" stroke="{DUSTY_ROSE}" stroke-width="1.2"/>
"""
    rows = []
    for k, w in enumerate([78, 60, 88, 48]):
        y = 92 + k * 30
        rows.append(f'<circle cx="326" cy="{y}" r="7" fill="{BLUSH}" stroke="{DUSTY_ROSE}"/>'
                    f'<path class="ck ck{k}" d="M322.5,{y} l2.6,2.8 l5,-5.6" fill="none" stroke="{ESPRESSO}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="12" stroke-dashoffset="0"/>'
                    f'<rect x="342" y="{y - 4}" width="{w}" height="8" rx="4" fill="{MUTED_ROSE if light else "#403638"}"/>'
                    f'<rect class="bar bar{k}" x="342" y="{y - 4}" width="{w}" height="8" rx="4" fill="{DUSTY_ROSE if light else BLUSH}"/>')
    css = "\n".join(
        f".ck{k} {{ animation: ck 8s ease-out {k * 0.5:.1f}s infinite; }} .bar{k} {{ transform-box: fill-box; transform-origin: left; animation: bar 8s ease-out {k * 0.5:.1f}s infinite; }}"
        for k in range(4)) + """
@keyframes ck { 0% { stroke-dashoffset: 12; } 12%, 88% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: 12; } }
@keyframes bar { 0% { transform: scaleX(0); } 14%, 88% { transform: scaleX(1); } 100% { transform: scaleX(0); } }
"""
    W, H, body, style = cover_frame(theme, "llm · evaluation", out + "".join(rows) + sparkle(452, 60, 7, DUSTY_ROSE if light else IVORY, "tw tw1"), "cj", css)
    return svg_doc(W, H, "LLM-as-a-Judge cover", "Chat bubbles next to a rubric card with checks and filling score bars.", body, style)


def cover_rag(theme):
    light = theme == "light"
    stroke = THEMES[theme]["border"]
    doc_f = IVORY if light else "#2A2225"
    line_c = MUTED_ROSE if light else "#856565"
    out = []
    for k in range(3):
        x, y = 44 + k * 14, 70 + k * 16
        out.append(f'<rect x="{x}" y="{y}" width="96" height="120" rx="12" fill="{doc_f}" stroke="{DUSTY_ROSE if k == 2 else stroke}"/>')
    for k in range(5):
        out.append(f'<line x1="88" y1="{124 + k * 14}" x2="{150 - (k % 2) * 22}" y2="{124 + k * 14}" stroke="{line_c}" stroke-width="4" stroke-linecap="round"/>')
    # retrieval flow
    for k, y in enumerate([110, 140, 170]):
        out.append(f'<path d="M168,{y} C210,{y} 222,140 262,140" fill="none" stroke="{line_c}" stroke-width="1.4"/>')
        out.append(f'<path class="flow f{k}" d="M168,{y} C210,{y} 222,140 262,140" fill="none" stroke="{DUSTY_ROSE if light else BLUSH}" stroke-width="3" stroke-linecap="round" stroke-dasharray="8 140" stroke-dashoffset="148"/>')
    out.append(f'<circle cx="282" cy="140" r="24" fill="{BLUSH}" stroke="{DUSTY_ROSE}" stroke-width="1.4"/>'
               f'<circle cx="279" cy="137" r="9" fill="none" stroke="{ESPRESSO}" stroke-width="2"/>'
               f'<line x1="285.5" y1="143.5" x2="292" y2="150" stroke="{ESPRESSO}" stroke-width="2.4" stroke-linecap="round"/>')
    for k, w in enumerate([120, 96, 80, 60]):
        y = 92 + k * 32
        hi = k == 0
        out.append(f'<rect x="326" y="{y}" width="128" height="22" rx="11" fill="{BLUSH if hi else doc_f}" stroke="{DUSTY_ROSE if hi else stroke}"/>'
                   f'<rect class="{"rank" if hi else ""}" x="336" y="{y + 8}" width="{w * .8:.0f}" height="6" rx="3" fill="{ESPRESSO if hi else line_c}" opacity="{1 if hi else .7}"/>')
    css = "\n".join(f".f{k} {{ animation: flow 3.6s linear {-k * 1.2:.1f}s infinite; }}" for k in range(3)) + """
@keyframes flow { to { stroke-dashoffset: 0; } }
.rank { transform-box: fill-box; transform-origin: left; animation: rank 3.6s ease-in-out infinite; }
@keyframes rank { 0%, 100% { transform: scaleX(.85); } 50% { transform: scaleX(1); } }
"""
    W, H, body, style = cover_frame(theme, "rag · retrieval", "".join(out), "cr", css)
    return svg_doc(W, H, "Vendor data enrichment RAG cover", "Documents flow into a retrieval step that returns a ranked list of candidates.", body, style)


def cover_dreamore(theme):
    light = theme == "light"
    stroke = DUSTY_ROSE
    out = f"""
<rect x="190" y="38" width="104" height="186" rx="20" fill="{'#2B2233' if light else '#221C26'}" stroke="{stroke}" stroke-width="1.4"/>
<rect x="222" y="46" width="40" height="8" rx="4" fill="{'#1B1520'}"/>
<path d="M254,104 A22,22 0 1 1 236,74 A17,17 0 1 0 254,104 Z" fill="{IVORY}"/>
<rect x="206" y="146" width="72" height="16" rx="8" fill="{BLUSH}"/>
<rect x="214" y="172" width="56" height="8" rx="4" fill="#5E4A6A" opacity=".8"/>
<rect x="222" y="188" width="40" height="8" rx="4" fill="#5E4A6A" opacity=".6"/>
{sparkle(214, 80, 4.5, IVORY, 'tw tw1')}{sparkle(272, 126, 3.5, IVORY, 'tw tw3')}{sparkle(266, 70, 3, IVORY, 'tw tw2')}
{sparkle(120, 90, 8, DUSTY_ROSE if light else IVORY, 'tw tw2')}{sparkle(372, 170, 7, DUSTY_ROSE if light else IVORY, 'tw tw4')}{sparkle(390, 80, 5, DUSTY_ROSE if light else IVORY, 'tw tw1')}
"""
    W, H, body, style = cover_frame(theme, "ui/ux · mobile", out, "cd")
    return svg_doc(W, H, "Dreamore cover", "A phone showing a crescent moon and stars, representing the Dreamore app design.", body, style)


# ---------------------------------------------------------------------------
# Technical toolkit
# ---------------------------------------------------------------------------
CUSTOM_GLYPHS = {
    "sql": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8" fill="none" stroke="currentColor" stroke-width="1.8"/>'
           '<path d="M4.5,5.5 v13 c0,1.6 3.4,2.8 7.5,2.8 s7.5,-1.2 7.5,-2.8 v-13 M4.5,12 c0,1.6 3.4,2.8 7.5,2.8 s7.5,-1.2 7.5,-2.8" fill="none" stroke="currentColor" stroke-width="1.8"/>',
    "faiss": "".join(f'<circle cx="{4 + (k % 4) * 5.3:.1f}" cy="{4 + (k // 4) * 5.3:.1f}" r="{1.9 if k in (5, 6, 10) else 1.3}" fill="currentColor"/>' for k in range(16)),
    "powerbi": '<rect x="3" y="11" width="4.5" height="10" rx="1.2" fill="currentColor"/><rect x="9.8" y="6" width="4.5" height="15" rx="1.2" fill="currentColor"/><rect x="16.5" y="2.5" width="4.5" height="18.5" rx="1.2" fill="currentColor"/>',
    "tableau": '<path d="M12,2 v20 M2,12 h20 M6,6 v4 M4,8 h4 M18,14 v4 M16,16 h4 M18,6 v4 M16,8 h4 M6,14 v4 M4,16 h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "vscode": '<path d="M8.5,7 L3.5,12 L8.5,17 M15.5,7 L20.5,12 L15.5,17 M13.5,5 L10.5,19" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "nltk": '<path d="M4,6 h16 M4,12 h11 M4,18 h14" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><circle cx="19" cy="12" r="2" fill="currentColor"/>',
}

TOOLKIT = [
    ("Languages", [("Python", "python"), ("R", "r"), ("Java", "openjdk"), ("Kotlin", "kotlin"),
                   ("PHP", "php"), ("JavaScript", "javascript"), ("SQL", "sql")]),
    ("AI & machine learning", [("PyTorch", "pytorch"), ("scikit-learn", "scikitlearn"),
                               ("Hugging Face", "huggingface"), ("FAISS", "faiss"), ("NLTK", "nltk")]),
    ("Data & visualization", [("pandas", "pandas"), ("NumPy", "numpy"), ("Jupyter", "jupyter"), ("Plotly", "plotly"),
                              ("Power BI", "powerbi"), ("Tableau", "tableau"), ("Looker Studio", "looker")]),
    ("Web development", [("Laravel", "laravel"), ("Livewire", "livewire"), ("Tailwind CSS", "tailwindcss"),
                         ("HTML5", "html5"), ("CSS", "css"), ("MySQL", "mysql")]),
    ("Tools", [("Git", "git"), ("GitHub", "github"), ("VS Code", "vscode"), ("Figma", "figma"),
               ("LaTeX", "latex"), ("n8n", "n8n"), ("Android Studio", "androidstudio")]),
]


def toolkit(theme: str) -> str:
    W = 1000
    row_h = 132
    H = 36 + row_h * len(TOOLKIT)
    light = theme == "light"
    t = THEMES[theme]
    cat_c = ROSE_BROWN if light else BLUSH
    lab_c = ESPRESSO if light else "#D8CACA"
    icon_c = ROSE_BROWN if light else BLUSH
    out = []
    labels = ""
    for r, (cat, items) in enumerate(TOOLKIT):
        y = 30 + r * row_h
        out.append(f'<text x="40" y="{y + 44}" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="27" fill="{cat_c}">{cat.replace("&", "&amp;")}</text>')
        if r:
            out.append(f'<line x1="40" y1="{y - 14}" x2="{W - 40}" y2="{y - 14}" stroke="{t["border"]}" stroke-width="1"/>')
        for k, (label, slug) in enumerate(items):
            x = 300 + k * 96
            fill = BLUSH if (k + r) % 2 == 0 else IVORY
            if not light:
                fill = "#2A2225" if (k + r) % 2 == 0 else "#262024"
            out.append(f'<rect x="{x}" y="{y + 8}" width="64" height="64" rx="18" fill="{fill}" stroke="{t["border"]}"/>')
            if slug in CUSTOM_GLYPHS:
                glyph = f'<g color="{icon_c}">{CUSTOM_GLYPHS[slug]}</g>'
            else:
                glyph = f'<path d="{icon_path(slug)}" fill="{icon_c}"/>'
            out.append(f'<g transform="translate({x + 18} {y + 26}) scale(1.17)">{glyph}</g>')
            out.append(f'<text x="{x + 32}" y="{y + 98}" text-anchor="middle" font-family="{SANS_STACK}" font-weight="500" font-size="14" fill="{lab_c}">{label}</text>')
            labels += label
    style = fonts_css({"serif-italic": "".join(c for c, _ in TOOLKIT), "sans": labels})
    desc = " ".join(f"{c}: {', '.join(l for l, _ in items)}." for c, items in TOOLKIT)
    return svg_doc(W, H, "Technical toolkit", desc, card(W, H, theme, "".join(out), "tk"), style)


# ---------------------------------------------------------------------------
# Social badges
# ---------------------------------------------------------------------------
LINKEDIN_GLYPH = '<rect x="2" y="2" width="20" height="20" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.9"/>' \
                 '<circle cx="7.6" cy="7.6" r="1.4" fill="currentColor"/><path d="M7.6,10.6 v6.6 M11.6,17.2 v-6.6 M11.6,13.4 c0,-1.9 1.2,-2.9 2.8,-2.9 c1.6,0 2.4,1 2.4,2.9 v3.8" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'
EMAIL_GLYPH = '<rect x="2.5" y="5" width="19" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="1.9"/>' \
              '<path d="M3.5,6.5 L12,13 L20.5,6.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/>'

BADGES = [("linkedin", "LinkedIn", LINKEDIN_GLYPH), ("email", "Email", EMAIL_GLYPH),
          ("github", "GitHub", None), ("instagram", "Instagram", None)]

# (fill, outline, foreground) per theme. Filled pills for the two primary contacts,
# outlined pills with a transparent inside for the rest, so nothing paints a dark block.
BADGE_STYLES = {
    "light": {"linkedin": ("#F7C9D1", "#F7C9D1", "#2A2024"), "email": (IVORY, MUTED_ROSE, "#2A2024"),
              "github": ("none", DUSTY_ROSE, ROSE_BROWN), "instagram": ("none", DUSTY_ROSE, ROSE_BROWN)},
    "dark": {"linkedin": ("#F7C9D1", "#F7C9D1", "#2A2024"), "email": (IVORY, IVORY, "#2A2024"),
             "github": ("none", "#F3C4CC", "#F3C4CC"), "instagram": ("none", "#F3C4CC", "#F3C4CC")},
}


def badge(key, label, glyph, theme):
    W, H = 176, 46
    bg, outline, fg = BADGE_STYLES[theme][key]
    g = f'<g color="{fg}">{glyph}</g>' if glyph else f'<path d="{icon_path(key)}" fill="{fg}"/>'
    body = f"""
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="23" fill="{bg}" stroke="{outline}" stroke-width="1.3"/>
<g transform="translate(20 12) scale(.92)">{g}</g>
<text x="54" y="29.5" font-family="{SANS_STACK}" font-weight="700" font-size="15.5" fill="{fg}" letter-spacing=".2">{label}</text>
"""
    return svg_doc(W, H, label, f"{label} badge", body, fonts_css({"sans-bold": label}))


def build_more():
    for th in BUILD_THEMES:
        write(ASSETS / f"neural-network-{th}.svg", neural_network(th))
        write(ASSETS / f"toolkit-{th}.svg", toolkit(th))
        write(ASSETS / "projects" / f"llm-judge-{th}.svg", cover_judge(th))
        write(ASSETS / "projects" / f"rag-{th}.svg", cover_rag(th))
        write(ASSETS / "projects" / f"dreamore-{th}.svg", cover_dreamore(th))
        for key, label, glyph in BADGES:
            write(ASSETS / "icons" / f"{key}-{th}.svg", badge(key, label, glyph, th))



# ---------------------------------------------------------------------------
# Hero banner v2: orbit emblem, constellations, in-banner typing line
# ---------------------------------------------------------------------------
INK = "#FBF1E6"        # warm ivory text on dark
PINK = "#F3C4CC"       # readable blush for the subtitle and prompt on dark
HERO_LINES = [
    "Building reliable AI systems",
    "Evaluating large language models",
    "Researching graph neural networks",
    "Learning how machines learn",
]


def typing_block(lines, cx, y, size, color, cursor_color, prefix="> ", pid="ty"):
    """Rotating typed lines with a static prompt, centered on cx. Returns (defs, body, css).

    Each character fades in at its own moment (opacity keyframes only), which works in
    every browser that renders animated SVG, including Safari. Without motion the first
    line is shown in full.
    """
    cw = size * 0.6
    char_t, hold_s, erase_t, gap_s = 0.06, 2.4, 0.025, 0.35
    slots = [len(l) * char_t + hold_s + len(l) * erase_t + gap_s for l in lines]
    total = sum(slots)
    pct = lambda t: max(0.0, min(100.0, t / total * 100))  # noqa: E731
    parts, css = [], []
    start = 0.0
    for i, line in enumerate(lines):
        n = len(line)
        full = (len(prefix) + n) * cw
        x0 = cx - full / 2
        xl = x0 + len(prefix) * cw
        t_typed = start + n * char_t
        t_erase0 = t_typed + hold_s
        t_end = t_erase0 + n * erase_t
        first = i == 0
        # prompt: visible for the whole slot
        pcls = f"{pid}p{i}"
        parts.append(f'<text class="{pcls}" x="{x0:.1f}" y="{y}" font-family="{MONO_STACK}" font-size="{size}" '
                     f'fill="{color}" opacity="{".75" if first else "0"}" xml:space="preserve">{prefix.strip()}</text>')
        css.append(f".{pcls}{{animation:{pcls} {total:.2f}s infinite}}"
                   f"@keyframes {pcls}{{0%,{pct(start) - .01 if start else 0:.3f}%{{opacity:0}}{pct(start):.3f}%,{pct(t_end):.3f}%{{opacity:.75}}{pct(t_end) + .01:.3f}%,100%{{opacity:0}}}}")
        for k, ch in enumerate(line):
            if ch == " ":
                continue
            cls = f"{pid}{i}c{k}"
            t_on = start + (k + 1) * char_t
            t_off = t_end - k * erase_t
            parts.append(f'<text class="{cls}" x="{xl + k * cw:.2f}" y="{y}" font-family="{MONO_STACK}" font-size="{size}" '
                         f'fill="{color}" opacity="{1 if first else 0}">{ch.replace("&", "&amp;")}</text>')
            css.append(f".{cls}{{animation:{cls} {total:.2f}s infinite step-end}}"
                       f"@keyframes {cls}{{0%{{opacity:0}}{pct(t_on):.3f}%{{opacity:1}}{pct(t_off):.3f}%,100%{{opacity:0}}}}")
        # cursor: jumps along with the typed characters
        kcls = f"{pid}k{i}"
        frames = [f"0%{{opacity:0;transform:translateX(0)}}"]
        frames.append(f"{pct(start):.3f}%{{opacity:1;transform:translateX(0)}}")
        for k in range(1, n + 1):
            frames.append(f"{pct(start + k * char_t):.3f}%{{opacity:1;transform:translateX({k * cw:.1f}px)}}")
        for k in range(n - 1, -1, -1):
            frames.append(f"{pct(t_erase0 + (n - k) * erase_t):.3f}%{{opacity:1;transform:translateX({k * cw:.1f}px)}}")
        frames.append(f"{pct(t_end) + .01:.3f}%,100%{{opacity:0;transform:translateX(0)}}")
        cursor_x = xl + 3 if not first else xl + n * cw + 3
        if first:
            parts.append(f'<rect class="{kcls}s" x="{cursor_x - n * cw:.1f}" y="{y - size * .85:.1f}" width="1.6" height="{size * 1.15:.1f}" fill="{cursor_color}" opacity="0"/>')
        parts.append(f'<rect class="{kcls}" x="{xl + 3:.1f}" y="{y - size * .85:.1f}" width="1.6" height="{size * 1.15:.1f}" fill="{cursor_color}" opacity="0"/>')
        css.append(f".{kcls}{{animation:{kcls} {total:.2f}s infinite step-end}}@keyframes {kcls}{{{''.join(frames)}}}")
        start += slots[i]
    return "", "".join(parts), "\n".join(css)


def hero_constellation(nodes, edges, prefix, base_delay, ink=INK, halo=IVORY, line=MUTED_ROSE):
    out, css = [], []
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{line}" stroke-width=".9" opacity=".45"/>')
    for k, (x, y) in enumerate(nodes):
        cls = f"{prefix}{k}"
        out.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{halo}" opacity=".08"/>'
                   f'<circle class="{cls}" cx="{x}" cy="{y}" r="3.6" fill="{ink}"/>')
        css.append(f".{cls} {{ transform-box: fill-box; transform-origin: center; animation: hglow 7s ease-in-out {-(base_delay + k * 1.1):.1f}s infinite; }}")
    return "".join(out), "\n".join(css)


def text_width(font_file: str, text: str, size: float, letter_spacing: float = 0) -> float:
    """Advance width of text in user units, from the font's own metrics."""
    from fontTools.ttLib import TTFont as _TTFont
    from brand import FONT_DIR
    f = _TTFont(FONT_DIR / font_file)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] for c in text if ord(c) in cmap) * size / upm + letter_spacing * len(text)


HERO_PALETTES = {
    # ink: name, tagline, sparkles; pink: subtitles, frame, orbit; cursor: typing caret
    "dark": {"ink": INK, "pink": PINK, "cursor": IVORY, "spark": INK, "line": MUTED_ROSE, "halo": IVORY,
             "glow_a": ".28", "glow_b": ".12"},
    "light": {"ink": CHARCOAL, "pink": ROSE_BROWN, "cursor": DUSTY_ROSE, "spark": DUSTY_ROSE, "line": DUSTY_ROSE,
              "halo": DUSTY_ROSE, "glow_a": ".18", "glow_b": ".28"},
}


def header_v2(theme: str = "dark") -> str:
    P = HERO_PALETTES[theme]
    INK, PINK = P["ink"], P["pink"]
    W, H = 1000, 528
    cx = W / 2
    # orbit emblem
    ox, oy, rx, ry, rot = cx, 112, 60, 27, -18
    orbit_path = (f"M{ox - rx},{oy} A{rx},{ry} 0 1 1 {ox + rx},{oy} A{rx},{ry} 0 1 1 {ox - rx},{oy} Z")
    left_nodes = [(96, 98), (150, 70), (210, 84), (184, 124), (132, 146), (86, 184)]
    left_edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 3), (4, 5)]
    right_nodes = [(930, 98), (890, 124), (842, 150), (818, 196), (872, 186), (922, 158)]
    right_edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (1, 5)]
    lnet, lcss = hero_constellation(left_nodes, left_edges, "hl", 0, P["spark"], P["halo"], P["line"])
    rnet, rcss = hero_constellation(right_nodes, right_edges, "hr", 3, P["spark"], P["halo"], P["line"])
    par, pcss = particles(12, (60, 40, 940, 460), theme, "h2", 9)
    tdefs, tbody, tcss = typing_block(HERO_LINES, cx, 474, 19, PINK, P["cursor"])
    sub_l, sub_r = "Computer Science Student", "Data & AI Enthusiast"
    sub_2 = "Passionate About Intelligent Systems"
    gap = 26
    w_l, w_r = text_width("Manrope-Medium.woff2", sub_l, 23, .3), text_width("Manrope-Medium.woff2", sub_r, 23, .3)
    x_l = cx - (w_l + 2 * gap + w_r) / 2
    x_star = x_l + w_l + gap
    sp = P["spark"]
    sparks = (sparkle(282, 150, 7, sp, "tw tw2") + sparkle(748, 176, 6.5, sp, "tw tw3")
              + sparkle(330, 60, 3, sp, "tw tw1") + sparkle(690, 74, 3.5, sp, "tw tw4")
              + sparkle(70, 300, 3, sp, "tw tw3") + sparkle(940, 330, 3, sp, "tw tw2"))
    body = f"""
<defs>
  <radialGradient id="h2glowA"><stop offset="0" stop-color="{DUSTY_ROSE}" stop-opacity="{P['glow_a']}"/><stop offset="1" stop-color="{DUSTY_ROSE}" stop-opacity="0"/></radialGradient>
  <radialGradient id="h2glowB"><stop offset="0" stop-color="{BLUSH}" stop-opacity="{P['glow_b']}"/><stop offset="1" stop-color="{BLUSH}" stop-opacity="0"/></radialGradient>
  <radialGradient id="h2star"><stop offset="0" stop-color="{IVORY}" stop-opacity=".55"/><stop offset="1" stop-color="{IVORY}" stop-opacity="0"/></radialGradient>
  <linearGradient id="h2fadeL" gradientUnits="userSpaceOnUse" x1="330" y1="0" x2="484" y2="0"><stop offset="0" stop-color="{PINK}" stop-opacity="0"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
  <linearGradient id="h2fadeR" gradientUnits="userSpaceOnUse" x1="516" y1="0" x2="670" y2="0"><stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>
  <clipPath id="h2clip"><rect width="{W}" height="{H}" rx="26"/></clipPath>
  {tdefs}
</defs>
<g clip-path="url(#h2clip)">
  <circle class="amb1" cx="830" cy="150" r="170" fill="url(#h2glowA)"/>
  <circle class="amb2" cx="170" cy="380" r="160" fill="url(#h2glowA)"/>
  <circle cx="500" cy="230" r="230" fill="url(#h2glowB)"/>
  <path d="M0,290 C60,270 120,230 150,170" fill="none" stroke="{P['line']}" stroke-width=".9" opacity=".35"/>
  <path d="M0,300 C70,284 128,246 160,186" fill="none" stroke="{P['line']}" stroke-width=".6" opacity=".2"/>
  <path d="M1000,276 C944,256 900,226 880,196" fill="none" stroke="{P['line']}" stroke-width=".9" opacity=".35"/>
  {lnet}{rnet}{par}{sparks}
</g>
<rect x="18" y="18" width="{W - 36}" height="{H - 36}" rx="20" fill="none" stroke="{PINK}" stroke-width="1.1" opacity=".55"/>
<!-- orbit emblem -->
<g transform="rotate({rot} {ox} {oy})">
  <path d="{orbit_path}" fill="none" stroke="{PINK}" stroke-width="1.3" opacity=".85"/>
  <circle class="orbiter" r="4.6" fill="{PINK}"/>
  <circle class="orbiter trail" r="8" fill="{PINK}" opacity=".18"/>
</g>
<circle class="breathe" cx="{ox}" cy="{oy}" r="30" fill="url(#h2star)"/>
<g class="breathe">{sparkle(ox, oy, 23, INK)}</g>
{sparkle(ox + 64, oy - 30, 7, P['spark'], 'tw tw1')}
<!-- text -->
<text x="{cx}" y="248" text-anchor="middle" font-family="{SERIF_STACK}" font-weight="600" font-size="86" fill="{INK}" letter-spacing=".5">{NAME}</text>
<text x="{x_l:.1f}" y="310" font-family="{SANS_STACK}" font-weight="500" font-size="23" fill="{PINK}" letter-spacing=".3">{sub_l}</text>
{sparkle(round(x_star, 1), 302, 7, P['spark'], 'tw tw2')}
<text x="{x_star + gap:.1f}" y="310" font-family="{SANS_STACK}" font-weight="500" font-size="23" fill="{PINK}" letter-spacing=".3">{sub_r.replace('&', '&amp;')}</text>
<text x="{cx}" y="344" text-anchor="middle" font-family="{SANS_STACK}" font-weight="500" font-size="19" fill="{PINK}" opacity=".82" letter-spacing=".4">{sub_2}</text>
<text x="{cx}" y="396" text-anchor="middle" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="31" fill="{INK}">{TAGLINE}</text>
<line x1="330" y1="432" x2="484" y2="432" stroke="url(#h2fadeL)" stroke-width="1.2"/>
<line x1="516" y1="432" x2="670" y2="432" stroke="url(#h2fadeR)" stroke-width="1.2"/>
{sparkle(cx, 432, 7, P['spark'], 'tw tw3')}
{tbody}
"""
    css = fonts_css({
        "serif-semibold": NAME,
        "serif-italic": TAGLINE,
        "sans": sub_l + sub_r + sub_2,
        "mono": "> " + "".join(HERO_LINES),
    }) + TWINKLE_CSS + lcss + rcss + pcss + tcss + f"""
.orbiter {{ offset-path: path('{orbit_path}'); offset-rotate: 0deg; animation: orbit 9s linear infinite; }}
.trail {{ animation-delay: -.12s; }}
@keyframes orbit {{ from {{ offset-distance: 0%; }} to {{ offset-distance: 100%; }} }}
.breathe {{ transform-box: fill-box; transform-origin: center; animation: breathe 6s ease-in-out infinite; }}
@keyframes breathe {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.08); opacity: .85; }} }}
@keyframes hglow {{ 0%, 70%, 100% {{ transform: scale(1); }} 82% {{ transform: scale(1.5); }} }}
.amb1, .amb2 {{ animation: amb 18s ease-in-out infinite alternate; }} .amb2 {{ animation-duration: 23s; }}
@keyframes amb {{ from {{ opacity: .7; transform: translate(0, 0); }} to {{ opacity: 1; transform: translate(-20px, 14px); }} }}
"""
    return svg_doc(W, H, f"{NAME}, {sub_l}, {sub_r}, {sub_2}",
                   f"Banner with an orbit emblem, the name {NAME}, the subtitle {sub_l}, {sub_r}, {sub_2}, the tagline "
                   f"{TAGLINE} and rotating lines: " + ". ".join(HERO_LINES) + ".", body, css)


if __name__ == "__main__":
    build_core()
    build_developer()
    build_more()
