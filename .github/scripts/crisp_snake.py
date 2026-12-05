"""Make Platane/snk contribution-snake SVGs match the pixel-art style.

snk draws rounded, anti-aliased cells. This rewrites them in place to square,
crisp-edged pixels: rounded corners are removed and geometricPrecision becomes
crispEdges. Safe to run more than once.

    python .github/scripts/crisp_snake.py assets/github-snake-dark.svg
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PANEL_BG = "#12182b"  # bg_panel in pixel_svg.py


def crispify(svg: str) -> str:
    svg = svg.replace("shape-rendering:geometricPrecision", "shape-rendering:crispEdges")
    svg = re.sub(r'\s(rx|ry)="[^"]*"', "", svg)
    if 'shape-rendering="crispEdges"' not in svg[:300]:
        svg = svg.replace("<svg ", '<svg shape-rendering="crispEdges" ', 1)
    # Solid panel background so the snake reads as a dark pixel panel in light mode too.
    if 'id="panel-bg"' not in svg:
        x, y, w, h = (int(float(v)) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split())
        bg = '<g id="panel-bg">' + "".join(
            # Beveled frame matching render_rpg_window in pixel_svg.py, at 3px per pixel.
            f'<rect x="{x+i}" y="{y+i}" width="{w-2*i}" height="{h-2*i}" fill="{c}"/>'
            for i, c in [(0, "#050811"), (3, "#58a6ff"), (6, "#2b4570"), (9, "#050811"), (12, PANEL_BG)]
        ) + "</g>"
        svg = re.sub(r"(<svg[^>]*>)", lambda m: m.group(1) + bg, svg, count=1)
    return svg


def main(paths: list[str]) -> int:
    if not paths:
        print("usage: crisp_snake.py SVG [SVG ...]", file=sys.stderr)
        return 2
    for name in paths:
        path = Path(name)
        path.write_text(crispify(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        print(f"crisped {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
