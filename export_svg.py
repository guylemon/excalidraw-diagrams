#!/usr/bin/env python3
"""Pure-Python SVG export of an .excalidraw scene (rectangles, text, straight/polyline arrows).
No browser involved. Usage: python3 export_svg.py scene.excalidraw out.svg"""
import json, sys
from xml.sax.saxutils import escape

src, dst = sys.argv[1], sys.argv[2]
scene = json.load(open(src))
els = [e for e in scene["elements"] if not e.get("isDeleted")]
PAD = 10

def bbox(e):
    if e["type"] in ("arrow", "line"):
        xs = [e["x"] + p[0] for p in e["points"]]; ys = [e["y"] + p[1] for p in e["points"]]
        return min(xs), min(ys), max(xs), max(ys)
    return e["x"], e["y"], e["x"] + e["width"], e["y"] + e["height"]

x0 = min(bbox(e)[0] for e in els) - PAD; y0 = min(bbox(e)[1] for e in els) - PAD
x1 = max(bbox(e)[2] for e in els) + PAD; y1 = max(bbox(e)[3] for e in els) + PAD
W, H = x1 - x0, y1 - y0
FONT = {1: "Virgil, Segoe Print, sans-serif", 2: "Helvetica, Arial, Liberation Sans, sans-serif", 3: "Cascadia, Consolas, monospace"}

out = [f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.2f} {H:.2f}">',
       f'<rect x="0" y="0" width="{W:.2f}" height="{H:.2f}" fill="{scene.get("appState", {}).get("viewBackgroundColor", "#ffffff")}"/>']

def dash(e):
    sw = e.get("strokeWidth", 1)
    if e.get("strokeStyle") == "dashed": return f' stroke-dasharray="{8 if sw == 1 else 4 * sw} {4 * sw}"'
    if e.get("strokeStyle") == "dotted": return f' stroke-dasharray="{sw} {2 * sw}"'
    return ""

def radius(e):
    r = e.get("roundness")
    if not r: return 0
    m = min(e["width"], e["height"])
    return min(32, m * 0.25) if r.get("type") == 3 else m * 0.25

def arrowhead(tip, prev, color, sw):
    import math
    dx, dy = tip[0] - prev[0], tip[1] - prev[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    size = 6 + 4 * sw
    bx, by = tip[0] - ux * size, tip[1] - uy * size
    px, py = -uy, ux
    w = size * 0.38
    pts = f'{tip[0]:.2f},{tip[1]:.2f} {bx + px * w:.2f},{by + py * w:.2f} {bx - px * w:.2f},{by - py * w:.2f}'
    return f'<polygon points="{pts}" fill="{color}" stroke="{color}" stroke-width="1" stroke-linejoin="round"/>'

for e in els:
    op = e.get("opacity", 100) / 100
    t = e["type"]
    if t in ("rectangle", "ellipse", "diamond"):
        x, y = e["x"] - x0, e["y"] - y0
        fill = e.get("backgroundColor", "transparent")
        common = f'fill="{fill}" stroke="{e["strokeColor"]}" stroke-width="{e.get("strokeWidth", 1)}"{dash(e)} opacity="{op}"'
        if t == "rectangle":
            rx = radius(e)
            out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{e["width"]:.2f}" height="{e["height"]:.2f}" rx="{rx:.2f}" ry="{rx:.2f}" {common}/>')
        elif t == "ellipse":
            out.append(f'<ellipse cx="{x + e["width"]/2:.2f}" cy="{y + e["height"]/2:.2f}" rx="{e["width"]/2:.2f}" ry="{e["height"]/2:.2f}" {common}/>')
        else:
            cx, cy = x + e["width"]/2, y + e["height"]/2
            out.append(f'<polygon points="{cx:.2f},{y:.2f} {x + e["width"]:.2f},{cy:.2f} {cx:.2f},{y + e["height"]:.2f} {x:.2f},{cy:.2f}" {common}/>')
    elif t in ("arrow", "line"):
        pts = [(e["x"] + p[0] - x0, e["y"] + p[1] - y0) for p in e["points"]]
        d = "M" + " L".join(f"{px:.2f} {py:.2f}" for px, py in pts)
        out.append(f'<path d="{d}" fill="none" stroke="{e["strokeColor"]}" stroke-width="{e.get("strokeWidth", 1)}" stroke-linejoin="round" stroke-linecap="round"{dash(e)} opacity="{op}"/>')
        if e.get("endArrowhead") == "arrow" and len(pts) >= 2:
            out.append(arrowhead(pts[-1], pts[-2], e["strokeColor"], e.get("strokeWidth", 1)))
        if e.get("startArrowhead") == "arrow" and len(pts) >= 2:
            out.append(arrowhead(pts[0], pts[1], e["strokeColor"], e.get("strokeWidth", 1)))
    elif t == "text":
        size = e["fontSize"]; lh = size * e.get("lineHeight", 1.25)
        lines = e["text"].split("\n")
        align = e.get("textAlign", "left")
        if align == "center": ax, anchor = e["x"] + e["width"] / 2, "middle"
        elif align == "right": ax, anchor = e["x"] + e["width"], "end"
        else: ax, anchor = e["x"], "start"
        ax -= x0
        for i, line in enumerate(lines):
            baseline = e["y"] - y0 + i * lh + size * 0.95
            out.append(f'<text x="{ax:.2f}" y="{baseline:.2f}" font-family="{FONT.get(e.get("fontFamily", 2))}" font-size="{size}px" fill="{e["strokeColor"]}" text-anchor="{anchor}" opacity="{op}" xml:space="preserve">{escape(line)}</text>')

out.append("</svg>")
open(dst, "w").write("\n".join(out))
print("wrote", dst, f"{W:.0f}x{H:.0f}")
