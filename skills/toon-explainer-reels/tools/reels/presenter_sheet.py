"""Render a presenter's character sheet (no arms + every pose, two with the mouth open, every expression) to PNG.

  .\\.venv\\Scripts\\python.exe tools\\reels\\presenter_sheet.py <out.png> [module]
module: a presenter module in tools/reels with host(p) and POSES (default duet_anime; also duet_host).
Light and dark cells, so the character is checked on both reel backgrounds. Modules with EXPR also get one cell per
expression (light background, mouth closed; "shocked" also with the O mouth open).
"""
import importlib
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
mod = importlib.import_module(sys.argv[2] if len(sys.argv) > 2 else "duet_anime")

out = Path(sys.argv[1])
exprs = [e for e in getattr(mod, "EXPR", {}) if e != "neutral"]
specs = [(pose, None, i in (2, 4), i < 2) for i, pose in enumerate(("none",) + mod.POSES)]
specs += [(None, e, False, True) for e in exprs] + ([(None, "shocked", True, True)] if "shocked" in exprs else [])
cells = []
for i, (pose, expr, mouth_open, light) in enumerate(specs):
    p = f"c{i}"
    svg = mod.host(p, expr=expr) if expr else mod.host(p)
    if pose:
        svg = svg.replace(f'id="{p}-arm-{pose}" opacity="0"', f'id="{p}-arm-{pose}" opacity="1"')
    if mouth_open:
        svg = svg.replace(f'id="{p}-mo" opacity="0"', f'id="{p}-mo" opacity="1"').replace(f'<g id="{p}-mc">', f'<g id="{p}-mc" opacity="0">')
    bg = "#F3EFE7" if light else "#0E1324"
    label = (expr or pose) + (" (open)" if mouth_open else "")
    cells.append(f'<div style="width:520px;height:620px;background:{bg};position:relative;overflow:hidden">'
                 f'<div style="position:absolute;left:20px;top:40px;transform:scale(.75);transform-origin:0 0">{svg}</div>'
                 f'<div style="position:absolute;left:10px;top:8px;font:700 22px sans-serif;color:#e95223">{label}</div></div>')
cols = 4
html = (f'<html><body style="margin:0;display:grid;grid-template-columns:repeat({cols},520px);gap:6px;background:#222">'
        + "".join(cells) + "</body></html>")
with sync_playwright() as pw:
    b = pw.chromium.launch()
    rows = -(-len(cells) // cols)
    pg = b.new_page(viewport={"width": cols * 526, "height": rows * 626})
    pg.set_content(html)
    pg.screenshot(path=str(out))
    b.close()
print(out)
