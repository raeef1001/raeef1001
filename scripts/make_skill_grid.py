#!/usr/bin/env python3
"""Generate borderless tech-stack grid SVGs (light/dark) for the profile README.

GitHub's CSS forces 1px borders + 6px/13px padding on markdown tables and the
sanitizer strips border/style attributes, so a table can never be borderless
there. This composite SVG draws the grid directly: icon (15px) over name,
cell padding halved (7px sides / 6px top-bottom), no borders.
Icons are Devicon SVGs fetched at generation time; output SVGs are committed.
"""
import pathlib, re, urllib.request, html
from PIL import ImageFont

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
FONT_LBL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
FONT_NM = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)

CATEGORIES = [
    ("Frontend", [("TypeScript", "typescript/typescript-original"), ("Next.js", "nextjs/nextjs-original"),
                  ("React", "react/react-original"), ("Tailwind CSS", "tailwindcss/tailwindcss-original"),
                  ("Redux", "redux/redux-original")]),
    ("Backend", [("Node.js", "nodejs/nodejs-original"), ("Spring Boot", "spring/spring-original"),
                 ("Python", "python/python-original")]),
    ("Databases", [("PostgreSQL", "postgresql/postgresql-original"), ("MongoDB", "mongodb/mongodb-original"),
                   ("Redis", "redis/redis-original"), ("Prisma", "prisma/prisma-original")]),
    ("DevOps", [("Docker", "docker/docker-original"), ("Kubernetes", "kubernetes/kubernetes-plain"),
                ("AWS", "amazonwebservices/amazonwebservices-original"), ("Prometheus", "prometheus/prometheus-original"),
                ("Grafana", "grafana/grafana-original")]),
    ("AI & ML", [("PyTorch", "pytorch/pytorch-original"), ("Scikit-learn", "scikitlearn/scikitlearn-original"),
                 ("TensorFlow", "tensorflow/tensorflow-original"), ("OpenCV", "opencv/opencv-original"),
                 ("Pandas", "pandas/pandas-original")]),
]

def icon_inner(path):
    url = f"https://cdn.jsdelivr.net/gh/devicons/devicon/icons/{path}.svg"
    with urllib.request.urlopen(url, timeout=20) as r:
        svg = r.read().decode()
    return re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)

ICONS = {}
for _, items in CATEGORIES:
    for name, path in items:
        ICONS[name] = icon_inner(path)
print("fetched icons:", len(ICONS))

W = 880
LABEL_H, CELL_H, GAP_BETWEEN, PADX, ICON, FONT = 24, 42, 12, 7, 15, 12

def build(theme, ink, muted):
    blocks = []
    y = 0
    # precompute cell widths
    layout = []
    total_h = 0
    for label, items in CATEGORIES:
        cells = []
        for name, _ in items:
            tw = FONT_NM.getlength(name) * 1.05
            cells.append((name, max(ICON, tw) + 2 * PADX))
        layout.append((label, cells))
        total_h += LABEL_H + CELL_H + GAP_BETWEEN
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {total_h}" width="{W}" height="{total_h}" role="img" aria-label="Tech stack">']
    for label, cells in layout:
        parts.append(f'<text x="0" y="{y+15}" font-family="Inter, -apple-system, sans-serif" font-size="13" font-weight="700" fill="{ink}">{html.escape(label)}</text>')
        x = 0
        cy = y + LABEL_H
        for name, cw in cells:
            ix = x + (cw - ICON) / 2
            parts.append(f'<svg x="{ix:.1f}" y="{cy+3}" width="{ICON}" height="{ICON}" viewBox="0 0 128 128">{ICONS[name]}</svg>')
            parts.append(f'<text x="{x+cw/2:.1f}" y="{cy+3+ICON+16}" text-anchor="middle" font-family="Inter, -apple-system, sans-serif" font-size="12" font-weight="600" fill="{ink}">{html.escape(name)}</text>')
            x += cw
        y += LABEL_H + CELL_H + GAP_BETWEEN
    parts.append("</svg>")
    p = OUT / f"skill-grid-{theme}.svg"
    p.write_text("".join(parts))
    print("wrote", p.name, f"{W}x{total_h}")

build("light", "#1f2328", "#656d76")
build("dark", "#e6edf3", "#8b949e")
