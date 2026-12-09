"""Build the toolbox, courses, contact buttons, and Run R panels.

Called from make_cards.py; can also be run on its own.
Writes light and dark SVGs into cards/.
"""
import base64
import html
import io
from pathlib import Path

from PIL import Image

from make_cards import FONT, ICONS, OUT, ROOT, THEMES, PILL_FONT, width

IMG = ROOT / "img"
PANEL_W = 860
ACCENT = {"light": "#0969da", "dark": "#4493f8"}
esc = html.escape


def svg_uri(path):
    return "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode()


def raster_uri(path, max_w, fmt="PNG", quality=82):
    im = Image.open(path)
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    if fmt == "JPEG":
        im.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True)
        mime = "image/jpeg"
    else:
        im.save(buf, "PNG", optimize=True)
        mime = "image/png"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def frame(w, h, theme, inner, label, radius=14):
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['bg']}"/><stop offset="1" stop-color="{t['bg2']}"/>
    </linearGradient>
    <filter id="ink"><feColorMatrix type="matrix" values="0 0 0 0 0.12  0 0 0 0 0.14  0 0 0 0 0.16  0 0 0 1 0"/></filter>
  </defs>
  <g font-family="{FONT}">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{radius}" fill="url(#g)" stroke="{t['border']}"/>
    {inner}
  </g>
</svg>
'''


# ---------- Languages & Tools ----------
TOOLS = [  # label, icon file, needs dark ink on light theme
    ("R", "R-logo.svg", False), ("Shiny", "shiny-hex.svg", False), ("RStudio", "RStudio-logo.svg", False),
    ("JavaScript", "JS-logo.svg", False), ("d3.js", "d3-logo.svg", False), ("HTML5", "HTML5-logo.svg", False),
    ("CSS3", "CSS3-logo.svg", False), ("LaTeX", "LaTeX_logo_white.svg", True), ("Tableau", "tableau-logo.svg", False),
    ("Photoshop", "Adobe-Photoshop-logo.svg", False), ("Hugo", "Hugo-logo.svg", False), ("Git", "git-logo.svg", False),
]
ALSO = ["Swift", "SwiftUI", "Electron", "Tauri", "Python", "SQL", "Qualtrics"]


def toolbox(theme):
    t = THEMES[theme]
    pad, gap, cols = 24, 12, 6
    tw = (PANEL_W - 2 * pad - (cols - 1) * gap) / cols
    th = 96
    parts = []
    for i, (label, icon, ink) in enumerate(TOOLS):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + gap), pad + r * (th + gap)
        filt = ' filter="url(#ink)"' if ink and theme == "light" else ""
        parts.append(
            f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="{th}" rx="10" fill="{t["bg2"] if theme == "light" else t["bg"]}" stroke="{t["border"]}"/>'
            f'<image x="{x + (tw - 84) / 2:.1f}" y="{y + 14}" width="84" height="40" href="{svg_uri(ICONS / icon)}"{filt}/>'
            f'<text x="{x + tw / 2:.1f}" y="{y + th - 16}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{t["body"]}">{esc(label)}</text>')
    rows = -(-len(TOOLS) // cols)
    y = pad + rows * (th + gap) + 10
    parts.append(f'<text x="{pad}" y="{y + 15}" font-size="12.5" font-weight="600" fill="{t["body"]}">Also working with</text>')
    x = pad + width("Also working with", PILL_FONT, 12.5) + 16
    accent = ACCENT[theme]
    for tag in ALSO:
        pw = width(tag, PILL_FONT, 11) + 18
        parts.append(
            f'<rect x="{x:.1f}" y="{y}" width="{pw:.1f}" height="22" rx="11" fill="{accent}" fill-opacity="{0.10 if theme == "light" else 0.16}" stroke="{accent}" stroke-opacity="0.35"/>'
            f'<text x="{x + pw / 2:.1f}" y="{y + 15}" text-anchor="middle" font-size="11" font-weight="600" fill="{accent}">{esc(tag)}</text>')
        x += pw + 6
    h = y + 22 + pad
    label = "Languages and tools: " + ", ".join(l for l, _, _ in TOOLS + [(a, 0, 0) for a in ALSO])
    return frame(PANEL_W, h, theme, "".join(parts), label)


# ---------- Courses (honeycomb) ----------
COURSES = [
    ("edp611", "EDP 611", "Measurement & Evaluation"), ("edp612", "EDP 612", "Intro to Research"),
    ("edp613", "EDP 613", "Statistical Methods I"), ("edp617", "EDP 617", "Program Evaluation"),
    ("edp618", "EDP 618", "Mixing Research Methods"), ("edp619", "EDP 619", "Survey Research Methods"),
    ("edp693e", "EDP 693E", "Data Visualization"), ("edp693g", "EDP 693G", "Social Network Analysis"),
]


def courses(theme):
    t = THEMES[theme]
    hw = 150
    hh = round(hw * 600 / 518)
    gap = 8
    step_x = hw + gap
    step_y = round(hh * 0.75) + gap * 0.85
    per_row = 4
    grid_w = per_row * step_x - gap + step_x / 2
    x0 = (PANEL_W - grid_w) / 2
    y0 = 26
    parts = []
    for i, (slug, code, title) in enumerate(COURSES):
        r, c = divmod(i, per_row)
        x = x0 + c * step_x + (step_x / 2 if r % 2 else 0)
        y = y0 + r * step_y
        parts.append(f'<image x="{x:.1f}" y="{y:.1f}" width="{hw}" height="{hh}" href="{raster_uri(IMG / f"{slug}.png", 300)}"><title>{esc(code)}: {esc(title)}</title></image>')
    y = y0 + step_y + hh + 30
    h = y0 + step_y + hh + 26
    return frame(PANEL_W, round(h), theme, "".join(parts),
                 "Graduate courses taught: " + "; ".join(f"{c} {n}" for _, c, n in COURSES))


def course_link(code, title, theme):
    """Course name as card-font text, so the caption matches the rest of the profile."""
    t = THEMES[theme]
    w, h = 200, 44
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(code)} {esc(title)}">'
            f'<g font-family="{FONT}" text-anchor="middle">'
            f'<text x="{w / 2}" y="18" font-size="14" font-weight="600" fill="{ACCENT[theme]}">{esc(code)}</text>'
            f'<text x="{w / 2}" y="36" font-size="13" fill="{t["title"]}">{esc(title)}</text>'
            f'</g></svg>')


# ---------- Contact buttons ----------
CONTACTS = [
    ("linkedin", "LinkedIn", "LinkedIn-logo.svg"),
    ("codepen", "CodePen", "codepen-logo.svg"),
    ("stackoverflow", "Stack Overflow", "stack-overflow-logo.svg"),
]


def button(label, icon, theme):
    t = THEMES[theme]
    w, h = 220, 52
    ink = ' filter="url(#ink)"' if (icon == "codepen-logo.svg" and theme == "light") else ""
    inner = (
        f'<image x="16" y="13" width="26" height="26" href="{svg_uri(ICONS / icon)}"{ink}/>'
        f'<text x="54" y="32" font-size="15" font-weight="600" fill="{t["title"]}">{esc(label)}</text>'
        f'<text x="{w - 18}" y="32" text-anchor="end" font-size="15" fill="{ACCENT[theme]}">↗</text>')
    return frame(w, h, theme, inner, label, radius=26)


# ---------- Interactive map button (retro game style) ----------
def explore_button():
    """Compact retro-style button that links to the interactive viewer.

    A dark screen with the notched gold frame used by the contribution graph,
    a thin inner line like a game dialog box, and a blinking selection arrow.
    Looks the same in light and dark themes.
    """
    w, h = 212, 44
    gold, cream, ink = "#f1d071", "#f2e5b5", "#10151b"
    px = [f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" fill="{ink}"/>',
          f'<rect x="4" y="0" width="{w - 8}" height="2" fill="{gold}"/>',
          f'<rect x="4" y="{h - 2}" width="{w - 8}" height="2" fill="{gold}"/>',
          f'<rect x="0" y="4" width="2" height="{h - 8}" fill="{gold}"/>',
          f'<rect x="{w - 2}" y="4" width="2" height="{h - 8}" fill="{gold}"/>']
    for x, y in [(2, 2), (w - 4, 2), (2, h - 4), (w - 4, h - 4)]:
        px.append(f'<rect x="{x}" y="{y}" width="2" height="2" fill="{gold}"/>')
    px.append(f'<rect x="6.5" y="6.5" width="{w - 13}" height="{h - 13}" fill="none" '
              'stroke="#b99a53" stroke-opacity="0.55"/>')
    # blinking selection arrow made of pixel blocks
    ax, ay = 22, h / 2 - 5
    arrow = "".join(
        f'<rect x="{ax + c * 2}" y="{ay + c * 2}" width="2" height="{10 - c * 4}" fill="{gold}"/>'
        for c in range(3))
    px.append(f'<g>{arrow}<animate attributeName="opacity" values="1;1;0;0" '
              'keyTimes="0;0.55;0.6;1" dur="1.4s" repeatCount="indefinite"/></g>')
    label = (f'<text x="{w / 2 + 8}" y="{h / 2 + 4.5}" text-anchor="middle" '
             'font-family="ui-monospace, Menlo, Consolas, monospace" font-weight="bold" '
             f'font-size="12" letter-spacing="0.4" fill="{cream}">EXPLORE THE MAP</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            'role="img" aria-label="Explore the interactive contribution map">'
            f'<g shape-rendering="crispEdges">{"".join(px)}</g>{label}</svg>\n')


# ---------- Run R ----------
def run_r(theme):
    w, pad = 560, 10
    im = Image.open(IMG / "run-r.png")
    iw = w - 2 * pad
    ih = round(im.height * iw / im.width)
    h = ih + 2 * pad
    inner = (f'<clipPath id="rc"><rect x="{pad}" y="{pad}" width="{iw}" height="{ih}" rx="8"/></clipPath>'
             f'<image x="{pad}" y="{pad}" width="{iw}" height="{ih}" clip-path="url(#rc)" href="{raster_uri(IMG / "run-r.png", 640, "JPEG")}"/>')
    return frame(w, h, theme, inner, "Run, or he's going to tell us about R again!")


def build():
    OUT.mkdir(exist_ok=True)
    n = 0
    for theme in THEMES:
        files = {f"toolbox-{theme}.svg": toolbox(theme), f"courses-{theme}.svg": courses(theme),
                 f"run-r-{theme}.svg": run_r(theme)}
        for slug, code, title in COURSES:
            files[f"courselink-{slug}-{theme}.svg"] = course_link(code, title, theme)
        for slug, label, icon in CONTACTS:
            files[f"contact-{slug}-{theme}.svg"] = button(label, icon, theme)
        for name, svg in files.items():
            (OUT / name).write_text(svg, encoding="utf-8")
            n += 1
    (OUT / "explore-map.svg").write_text(explore_button(), encoding="utf-8")
    n += 1
    print(f"Wrote {n} panels to {OUT}")


if __name__ == "__main__":
    build()
