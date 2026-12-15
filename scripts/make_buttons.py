#!/usr/bin/env python3
"""Generate shadcn/ui-style button SVGs (light/dark) for the profile README.

shadcn defaults: h-9 (36px), rounded-md (6px), px-4, text-sm font-medium,
primary = bg #09090b / text #fafafa (inverted in dark), secondary = bordered.
Icons: simple-icons (fill) for brands, lucide-static (stroke) for mail/calendar/globe.
Run locally (needs network); generated SVGs are committed as static assets.
"""
import pathlib, re, urllib.request
from PIL import ImageFont

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "buttons"
OUT.mkdir(parents=True, exist_ok=True)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)

def fetch(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.read().decode()

def simple_icon(name):
    svg = fetch(f"https://cdn.jsdelivr.net/npm/simple-icons/icons/{name}.svg")
    m = re.search(r'<path d="([^"]+)"', svg)
    assert m, name
    return ("fill", m.group(1))

def lucide_icon(name):
    svg = fetch(f"https://cdn.jsdelivr.net/npm/lucide-static/icons/{name}.svg")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    return ("stroke", inner)

ICONS = {
    "calendar": lucide_icon("calendar"),
    "mail": lucide_icon("mail"),
    "globe": lucide_icon("globe"),
    "github": simple_icon("github"),
    "linkedin": simple_icon("linkedin"),
    "x": simple_icon("x"),
    "medium": simple_icon("medium"),
}

THEMES = {
    "light": {
        "primary": {"bg": "#09090b", "fg": "#fafafa", "border": "#09090b"},
        "secondary": {"bg": "#ffffff", "fg": "#09090b", "border": "#e4e4e7"},
    },
    "dark": {
        "primary": {"bg": "#fafafa", "fg": "#09090b", "border": "#fafafa"},
        "secondary": {"bg": "#27272a", "fg": "#fafafa", "border": "#3f3f46"},
    },
}

def button(name, label, icon, variant):
    tw = FONT.getlength(label) * 1.06 + 6  # DejaVu wider than Inter; safety margin
    h, pad, isz, gap = 36, 16, 16, 8
    w = int(pad + isz + gap + tw + pad + 1)
    iy = (h - isz) / 2
    tx = pad + isz + gap
    kind, data = ICONS[icon]
    for theme, variants in THEMES.items():
        c = variants[variant]
        if kind == "fill":
            icon_svg = f'<g transform="translate({pad},{iy:.1f}) scale({isz/24:.4f})"><path d="{data}" fill="{c["fg"]}"/></g>'
        else:
            icon_svg = (f'<g transform="translate({pad},{iy:.1f}) scale({isz/24:.4f})" fill="none" '
                        f'stroke="{c["fg"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{data}</g>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w/2:.1f}" height="{h/2:.1f}" '
               f'role="img" aria-label="{label}">'
               f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="{c["bg"]}" stroke="{c["border"]}"/>'
               f'{icon_svg}'
               f'<text x="{tx}" y="{h/2+1}" dominant-baseline="central" font-family="Inter, -apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" '
               f'font-size="14" font-weight="500" fill="{c["fg"]}">{label}</text></svg>')
        p = OUT / f"{name}-{theme}.svg"
        p.write_text(svg)
        print("wrote", p.name, f"{w}x{h}")

button("book", "Book an intro call", "calendar", "primary")
button("email", "Send an email", "mail", "secondary")
button("github", "GitHub", "github", "secondary")
button("linkedin", "LinkedIn", "linkedin", "secondary")
button("x", "X", "x", "secondary")
button("medium", "Medium", "medium", "secondary")
button("portfolio", "Portfolio", "globe", "secondary")
