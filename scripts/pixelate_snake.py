#!/usr/bin/env python3
"""Post-process Platane/snk SVG output into a pixel-art variant.

- Square corners everywhere (rx=0 on cells + snake segments)
- shape-rendering: crispEdges (hard pixel edges)
- Snake in the original snk colors (purple #bd93f9 light / pink #ff79c6 dark) + GitHub green dot ramp
- Drops snk's bottom progress-bar track rects (class "u ...")

Palette is chosen by filename: *dracula* -> dark, otherwise light.
Usage: python3 scripts/pixelate_snake.py <svg> [<svg> ...]
"""
import re, sys, pathlib

LIGHT = {"--ce": "#ebedf0", "--c0": "#ebedf0", "--c1": "#9be9a8", "--c2": "#40c463",
         "--c3": "#30a14e", "--c4": "#216e39", "--cs": "#bd93f9", "--cb": "#1b1f230a"}
DARK = {"--ce": "#161b22", "--c0": "#161b22", "--c1": "#0e4429", "--c2": "#006d32",
        "--c3": "#26a641", "--c4": "#39d353", "--cs": "#ff79c6", "--cb": "#1b1f230a"}

def pixelate(text: str, palette: dict) -> str:
    s = text
    for k, v in palette.items():
        s = re.sub(rf'({re.escape(k)}:)(#[0-9a-fA-F]{{3,8}})', rf'\g<1>{v}', s, count=1)
    s = re.sub(r'<rect class="u [^/]*/>', '', s)
    s = re.sub(r'rx="[^"]+"', 'rx="0"', s)
    s = s.replace("shape-rendering:geometricPrecision", "shape-rendering:crispEdges")
    if 'shape-rendering="crispEdges"' not in s:
        s = s.replace("<svg ", '<svg shape-rendering="crispEdges" ', 1)
    return s

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: pixelate_snake.py <svg> [<svg> ...]")
    for arg in sys.argv[1:]:
        p = pathlib.Path(arg)
        pal = DARK if "dracula" in p.name else LIGHT
        p.write_text(pixelate(p.read_text(), pal))
        print("pixelated", p)
