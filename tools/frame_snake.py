"""Wraps the generated contribution snake in a pixel frame, in place.

Usage:  python3 tools/frame_snake.py <dist-dir>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import ptext, ptext_width  # noqa: E402
from stats import TILE, frame  # noqa: E402

for name in ("dark", "light"):
    path = os.path.join(sys.argv[1], f"snake-{name}.svg")
    src = open(path).read()
    if "data-framed" in src:
        continue
    m = re.search(r'viewBox="([-\d. ]+)"', src)
    vx, vy, vw, vh = (float(v) for v in m.group(1).split())
    t = TILE[name]
    W = 1280
    inner_w = W - 80
    inner_h = inner_w * vh / vw
    H = int(inner_h + 110)
    title = "THE SNAKE EATS MY COMMITS"
    body = re.sub(r"^<\?xml[^>]*>\s*", "", src.strip())
    tag_end = body.index(">")
    tag = re.sub(r'\s(width|height|x|y)="[^"]*"', "", body[:tag_end])
    tag = tag.replace("<svg", f'<svg x="40" y="72" width="{inner_w:.0f}" height="{inner_h:.0f}"', 1)
    inner = tag + body[tag_end:]
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" data-framed="1" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'{frame(t, W, H)}{ptext(title, 34, 30, 3, t["gold"])}'
           f'{ptext("PUBLIC ACTIVITY", W - 34 - ptext_width("PUBLIC ACTIVITY", 2), 34, 2, t["sub"])}'
           f'{inner}</svg>')
    open(path, "w").write(out + "\n")
