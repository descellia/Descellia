"""Shared design tokens and helpers for Descellia Ng's GitHub profile assets.

Theme: "Blush & Ivory, Quiet Intelligence".
Every SVG built from this module:
  * embeds only the glyphs it needs from OFL-licensed fonts (see scripts/fonts),
  * animates with CSS keyframes so `prefers-reduced-motion` can switch motion off,
  * looks complete in its static state (keyframes only describe the motion).
"""

from __future__ import annotations

import base64
import io
import re
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "scripts" / "fonts"
ICON_DIR = ROOT / "scripts" / "icons"

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
BLUSH = "#FFDDDD"        # primary brand color
IVORY = "#FFF4DE"        # secondary brand color
PEARL = "#FFFAF8"
CHAMPAGNE = "#F8ECE8"
MUTED_ROSE = "#E8C4C4"
DUSTY_ROSE = "#C99A9A"
ROSE_BROWN = "#856565"
ESPRESSO = "#524343"
CHARCOAL = "#302929"

THEMES = {
    "light": {
        "bg": "#FFFFFF",
        "surface": PEARL,
        "surface2": "#FFFFFF",
        "text": CHARCOAL,
        "text2": ROSE_BROWN,
        "muted": ESPRESSO,
        "border": "#F0DEDA",
        "line": MUTED_ROSE,
        "accent": ROSE_BROWN,
        "node": BLUSH,
        "node_stroke": DUSTY_ROSE,
        "glow": IVORY,
        "card_a": PEARL,
        "card_b": IVORY,
        "orb_opacity": "0.85",
        "tile": BLUSH,
        "tile2": IVORY,
        "icon": ROSE_BROWN,
    },
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "surface2": "#1C1A1D",
        "text": "#FFF8F5",
        "text2": "#D8CACA",
        "muted": "#D8CACA",
        "border": "#403638",
        "line": "#5E4A4C",
        "accent": BLUSH,
        "node": BLUSH,
        "node_stroke": "#E8C4C4",
        "glow": IVORY,
        "card_a": "#161B22",
        "card_b": "#1E1A1D",
        "orb_opacity": "0.16",
        "tile": "#2A2225",
        "tile2": "#262024",
        "icon": BLUSH,
    },
}

SANS_STACK = "'Manrope', 'Plus Jakarta Sans', 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif"
SERIF_STACK = "'Cormorant Garamond', 'Playfair Display', Georgia, 'Times New Roman', serif"
MONO_STACK = "'JetBrains Mono', 'Fira Code', 'IBM Plex Mono', ui-monospace, Menlo, Consolas, monospace"

FONTS = {
    "serif": ("Cormorant Garamond", "CormorantGaramond-Medium.woff2", 500, "normal"),
    "serif-semibold": ("Cormorant Garamond", "CormorantGaramond-SemiBold.woff2", 600, "normal"),
    "serif-italic": ("Cormorant Garamond", "CormorantGaramond-MediumItalic.woff2", 500, "italic"),
    "sans": ("Manrope", "Manrope-Medium.woff2", 500, "normal"),
    "sans-bold": ("Manrope", "Manrope-Bold.woff2", 700, "normal"),
    "mono": ("JetBrains Mono", "JetBrainsMono-Regular.woff2", 400, "normal"),
}

REDUCED_MOTION = (
    "@media (prefers-reduced-motion: reduce) {"
    " *, *::before, *::after { animation: none !important; transition: none !important; } }"
)


def font_face(key: str, text: str) -> str:
    """Return an @font-face rule embedding a WOFF2 subset with just the glyphs in `text`."""
    family, filename, weight, style = FONTS[key]
    font = TTFont(FONT_DIR / filename, recalcTimestamp=False)
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga"]
    options.name_IDs = []
    options.notdef_outline = True
    subsetter = subset.Subsetter(options)
    chars = set(text) | {" "}
    subsetter.populate(unicodes=[ord(c) for c in chars])
    subsetter.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return (
        f"@font-face {{ font-family: '{family}'; font-style: {style}; font-weight: {weight};"
        f" src: url(data:font/woff2;base64,{data}) format('woff2'); }}"
    )


def fonts_css(usage: dict[str, str]) -> str:
    """usage maps a FONTS key to all the text rendered with it."""
    return "\n".join(font_face(k, t) for k, t in usage.items() if t)


def svg_doc(width: int, height: int, title: str, desc: str, body: str, css: str = "",
            decorative: bool = False) -> str:
    """Wrap SVG body in a document with accessible title/desc and reduced-motion CSS."""
    role = 'aria-hidden="true"' if decorative else 'role="img" aria-labelledby="t d"'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" {role} preserveAspectRatio="xMidYMid meet">\n'
        f'<title id="t">{escape(title)}</title>\n<desc id="d">{escape(desc)}</desc>\n'
        f"<style>\n{css}\n{REDUCED_MOTION}\n</style>\n{body}\n</svg>\n"
    )


def sparkle(cx: float, cy: float, r: float, fill: str, cls: str = "", opacity: float = 1) -> str:
    """Four-point star centered at (cx, cy) with outer radius r."""
    i = r * 0.22
    d = (f"M{cx},{cy - r} Q{cx + i},{cy - i} {cx + r},{cy} Q{cx + i},{cy + i} {cx},{cy + r} "
         f"Q{cx - i},{cy + i} {cx - r},{cy} Q{cx - i},{cy - i} {cx},{cy - r} Z")
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} d="{d}" fill="{fill}" opacity="{opacity}"/>'


def flower(cx: float, cy: float, r: float, petal: str, center: str, cls: str = "",
           petals: int = 5, stroke: str | None = None) -> str:
    """Small stylised flower built from ellipse petals."""
    parts = []
    s = f' stroke="{stroke}" stroke-width="0.8"' if stroke else ""
    for k in range(petals):
        ang = 360 / petals * k
        parts.append(
            f'<ellipse cx="{cx}" cy="{cy - r * 0.55}" rx="{r * 0.42}" ry="{r * 0.6}" fill="{petal}"{s} '
            f'transform="rotate({ang:.1f} {cx} {cy})"/>'
        )
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.28}" fill="{center}"/>')
    c = f' class="{cls}"' if cls else ""
    return f"<g{c}>" + "".join(parts) + "</g>"


_ICON_PATH = re.compile(r'<path d="([^"]+)"')


def icon_path(slug: str) -> str:
    """Return the 24x24 path data of a Simple Icons (CC0) icon stored in scripts/icons."""
    svg = (ICON_DIR / f"{slug}.svg").read_text()
    m = _ICON_PATH.search(svg)
    if not m:
        raise ValueError(f"No path in icon {slug}")
    return m.group(1)


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}  ({len(content.encode()) / 1024:.1f} KB)")
