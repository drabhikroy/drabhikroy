#!/usr/bin/env python3
"""Build light and dark SVG project cards for the profile README.

Run from the repo root:  python3 scripts/make_cards.py
Writes cards/<slug>-light.svg and cards/<slug>-dark.svg.
Icons are inlined as data URIs, because an SVG shown through <img>
cannot load other files.
"""
import base64
import html
from pathlib import Path

try:
    from PIL import ImageFont
except ImportError:  # fall back to a rough width estimate
    ImageFont = None

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
OUT = ROOT / "cards"

W, H = 420, 140
PAD = 22
ICON = 52
TEXT_X = PAD + ICON + 18
TEXT_W = W - TEXT_X - PAD
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"

THEMES = {
    "light": dict(bg="#ffffff", bg2="#f6f8fa", border="#d0d7de", title="#1f2328",
                  body="#59636e", pill_text_mix=0.0),
    "dark": dict(bg="#161b22", bg2="#0d1117", border="#30363d", title="#e6edf3",
                 body="#9198a1", pill_text_mix=0.0),
}

# accent per group: (light-theme color, dark-theme color)
ACCENTS = {
    "research": ("#0969da", "#4493f8"),
    "desktop": ("#8250df", "#ab7df8"),
    "mac": ("#bf3989", "#f778ba"),
    "earlier": ("#1a7f37", "#3fb950"),
}

PROJECTS = [
    # slug, name, icon file, description, tags, group
    ("daybreak", "Daybreak", "daybreak-icon-dark.svg",
     "Statistical analysis and automated reporting.", ["R Shiny", "Local ML"], "research"),
    ("causality", "Causality", "causality-icon-dark.svg",
     "Quasi-experimental analysis and causal inference.", ["R Shiny", "Local ML"], "research"),
    ("nonconformity", "Nonconformity", "nonconformity-icon-dark.svg",
     "Trends and pattern discovery in operational time series.", ["R Shiny", "Local ML"], "research"),
    ("tessera", "Tessera", "tessera-icon-dark.svg",
     "Social network patterns, explained in plain English.", ["R Shiny", "Local ML"], "research"),
    ("overmaps", "Overmaps", "overmaps-icon-dark.svg",
     "Poster-quality street network maps of any place, with a history window for ancient cities.",
     ["R Shiny", "OpenStreetMap"], "research"),
    ("chenoot", "Chenoot", "chenoot-icon.svg",
     "Design and build survey instruments.", ["Electron", "Cross-platform", "Local ML"], "desktop"),
    ("goodr", "goodR", "goodR-icon.svg",
     "An IDE for writing and programming in R.", ["Tauri", "macOS", "Local ML"], "desktop"),
    ("docuherence", "Docuherence", "docuherence-icon.svg",
     "Every version of your Word documents, and co-writing without lost changes.",
     ["Electron", "Cross-platform"], "desktop"),
    ("the-brightening", "The Brightening", "the-brightening-icon.svg",
     "Pushes a MacBook Pro XDR display past its usual brightness limit.", ["Swift", "Menu bar"], "mac"),
    ("scrippy", "Scrippy", "scrippy-icon.svg",
     "A Finder Quick Action that converts images to any format your Mac can write.",
     ["Swift", "Finder"], "mac"),
    ("rank-and-folder", "Rank & Folder", "Rank&Folder-Dark.svg",
     "Saved grouping and sorting rules for each folder.", ["Swift", "Finder", "Local ML"], "mac"),
    ("eigenframe", "Eigenframe", "eigenframe-icon.svg",
     "Dynamic and static wallpapers across Spaces.", ["Swift", "Spaces"], "mac"),
    ("on-color-theory", "On Color Theory", "OnColorTheory.svg",
     "See how color values behave and check the ones you plan to use.", ["Swift", "Local ML"], "mac"),
    ("hyper-cards", "Hyper Cards", "hyper-cards-bolt.svg",
     "Groups terminal commands and output into cards you can copy, collapse, and search.",
     ["JavaScript", "Hyper"], "mac"),
    ("visualizations", "Visualizations", "visualizations-logo.svg",
     "Static and interactive data visualizations exploring communication approaches.",
     ["Data Visualization"], "earlier"),
    ("shiny-apps", "R Shiny Apps", "shiny-apps-logo.svg",
     "Public Shiny applications for exploring data analysis workflows.", ["R Shiny"], "earlier"),
    ("random-macos-cli", "Random macOS CLI", "terminal-logo.svg",
     "Useful macOS terminal commands, snippets, and small automation scripts.", ["Shell", "macOS"], "earlier"),
    ("qualtrics-snippets", "Qualtrics Snippets", "qualtrics-snippets-logo.svg",
     "Reusable snippets and utilities for Qualtrics workflows.", ["Qualtrics"], "earlier"),
]


def _font(size, bold=False):
    if ImageFont is None:
        return None
    names = ["Inter-SemiBold.otf" if bold else "Inter-Regular.otf",
             "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for n in names:
        for d in ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/dejavu",
                  "/Library/Fonts", "/System/Library/Fonts"]:
            p = Path(d) / n
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return None


BODY_FONT = _font(13)
PILL_FONT = _font(11, bold=True)


def width(text, font, size):
    if font is not None:
        return font.getlength(text) * 1.06  # small margin for system-font differences
    return len(text) * size * 0.56


def wrap(text, max_w, size=13, lines=2):
    words, out, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if width(trial, BODY_FONT, size) <= max_w:
            cur = trial
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    if len(out) > lines:
        raise ValueError(f"Description too long for {lines} lines: {text!r}")
    return out


def icon_uri(name):
    data = (ICONS / name).read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode()


def card(slug, name, icon, desc, tags, group, theme):
    t = THEMES[theme]
    accent = ACCENTS[group][0 if theme == "light" else 1]
    esc = html.escape
    lines = wrap(desc, TEXT_W)
    desc_svg = "".join(
        f'<tspan x="{TEXT_X}" dy="{0 if i == 0 else 19}">{esc(l)}</tspan>' for i, l in enumerate(lines))

    pills, x = [], TEXT_X
    for tag in tags:
        pw = width(tag, PILL_FONT, 11) + 18
        pills.append(
            f'<rect x="{x:.1f}" y="{H - PAD - 22}" width="{pw:.1f}" height="22" rx="11" '
            f'fill="{accent}" fill-opacity="{0.10 if theme == "light" else 0.16}" '
            f'stroke="{accent}" stroke-opacity="0.35"/>'
            f'<text x="{x + pw / 2:.1f}" y="{H - PAD - 7}" text-anchor="middle" '
            f'font-size="11" font-weight="600" fill="{accent}">{esc(tag)}</text>')
        x += pw + 6

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(name)}: {esc(desc)}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['bg']}"/>
      <stop offset="1" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="a" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent}"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="c"><rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14"/></clipPath>
  </defs>
  <g font-family="{FONT}">
    <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="url(#g)" stroke="{t['border']}"/>
    <rect x="0" y="0" width="{W}" height="3" fill="url(#a)" clip-path="url(#c)"/>
    <image x="{PAD}" y="{PAD}" width="{ICON}" height="{ICON}" href="{icon_uri(icon)}"/>
    <text x="{TEXT_X}" y="{PAD + 17}" font-size="17" font-weight="600" fill="{t['title']}">{esc(name)}</text>
    <text x="{TEXT_X}" y="{PAD + 40}" font-size="13" fill="{t['body']}">{desc_svg}</text>
    {''.join(pills)}
  </g>
</svg>
'''


def main():
    OUT.mkdir(exist_ok=True)
    for p in PROJECTS:
        for theme in THEMES:
            (OUT / f"{p[0]}-{theme}.svg").write_text(card(*p, theme), encoding="utf-8")
    print(f"Wrote {len(PROJECTS) * 2} project cards to {OUT}")
    import make_panels  # the toolbox, courses, contact buttons, and Run R frame
    make_panels.build()


if __name__ == "__main__":
    main()
