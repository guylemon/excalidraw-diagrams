#!/usr/bin/env python3
"""Generate tesla-browser-article-narration.excalidraw"""
import json, random, time

random.seed(20261222)
NOW = int(time.time() * 1000)
elements = []
by_id = {}

PAL = {
    "driver":  ("#d0ebff", "#1971c2"),
    "grok":    ("#e5dbff", "#6741d9"),
    "browser": ("#ffe8cc", "#e8590c"),
    "dom":     ("#fff3bf", "#f08c00"),
    "extract": ("#ffec99", "#e67700"),
    "tts":     ("#d3f9d8", "#2f9e44"),
    "audio":   ("#c3fae8", "#0ca678"),
    "context": ("#f8f0fc", "#9c36b5"),
}
INK = "#1e1e1e"

def base(id, type_, x, y, w, h, stroke, bg="transparent", **kw):
    e = {
        "id": id, "type": type_, "x": x, "y": y, "width": w, "height": h,
        "angle": 0, "strokeColor": stroke, "backgroundColor": bg,
        "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid",
        "roughness": 0, "opacity": 100, "groupIds": [], "frameId": None,
        "roundness": None, "seed": random.randint(1, 2**31),
        "version": 1, "versionNonce": random.randint(1, 2**31),
        "isDeleted": False, "boundElements": [], "updated": NOW,
        "link": None, "locked": False,
    }
    e.update(kw)
    elements.append(e); by_id[id] = e
    return e

CHAR_W = {1: 0.58, 2: 0.56, 3: 0.62}

def text_dims(text, size, ff):
    lines = text.split("\n")
    w = max(len(l) for l in lines) * size * CHAR_W[ff]
    h = len(lines) * size * 1.25
    return w, h

def make_text(id, text, x, y, size, color=INK, align="center", valign="middle",
              container=None, ff=2, groups=()):
    w, h = text_dims(text, size, ff)
    e = base(id, "text", x, y, w, h, color, ff=None)
    del e["ff"]
    e.update({
        "fontSize": size, "fontFamily": ff, "text": text, "originalText": text,
        "textAlign": align, "verticalAlign": valign, "containerId": container,
        "autoResize": True, "lineHeight": 1.25,
    })
    e["groupIds"] = list(groups)
    return e

def free_text(id, text, x, y, size, color=INK, align="left", ff=2):
    w, h = text_dims(text, size, ff)
    if align == "center":
        x = x - w / 2
    return make_text(id, text, x, y, size, color, align, "top", None, ff)

def box(id, x, y, w, h, label, pal, groups, size=20, dashed=False, stroke_w=2):
    fill, stroke = PAL[pal] if isinstance(pal, str) else pal
    r = base(id, "rectangle", x, y, w, h, stroke, fill, strokeWidth=stroke_w,
             strokeStyle="dashed" if dashed else "solid", roundness={"type": 3})
    r["groupIds"] = list(groups)
    tw, th = text_dims(label, size, 2)
    t = make_text(id + "-label", label, x + (w - tw) / 2, y + (h - th) / 2, size,
                  INK, "center", "middle", id, 2, groups)
    r["boundElements"].append({"type": "text", "id": t["id"]})
    return r

def zone(id, x, y, w, h, fill, stroke, groups):
    r = base(id, "rectangle", x, y, w, h, stroke, fill, strokeWidth=2,
             strokeStyle="dashed", roundness={"type": 3}, opacity=100)
    r["groupIds"] = list(groups)
    return r

def side_point(shape, side, frac=0.5):
    x, y, w, h = shape["x"], shape["y"], shape["width"], shape["height"]
    return {
        "top": (x + w * frac, y), "bottom": (x + w * frac, y + h),
        "left": (x, y + h * frac), "right": (x + w, y + h * frac),
    }[side]

def arrow(id, src, src_side, dst, dst_side, label=None, color="#343a40",
          dashed=False, via=None, src_frac=0.5, dst_frac=0.5, label_size=16,
          both=False, label_color=None, label_at=None):
    sx, sy = side_point(src, src_side, src_frac)
    ex, ey = side_point(dst, dst_side, dst_frac)
    pts = [(sx, sy)] + list(via or []) + [(ex, ey)]
    rel = [[px - sx, py - sy] for px, py in pts]
    xs = [p[0] for p in rel]; ys = [p[1] for p in rel]
    a = base(id, "arrow", sx, sy, max(xs) - min(xs), max(ys) - min(ys), color,
             strokeWidth=2, strokeStyle="dashed" if dashed else "solid",
             roundness=None)
    a.update({
        "points": rel, "lastCommittedPoint": None,
        "startBinding": {"elementId": src["id"], "focus": 0, "gap": 1},
        "endBinding": {"elementId": dst["id"], "focus": 0, "gap": 1},
        "startArrowhead": "arrow" if both else None, "endArrowhead": "arrow",
        "elbowed": False,
    })
    src["boundElements"].append({"type": "arrow", "id": id})
    dst["boundElements"].append({"type": "arrow", "id": id})
    if label:
        # midpoint of the longest segment
        if label_at is not None:
            mx, my = label_at
        else:
            segl = [abs(pts[i+1][0]-pts[i][0]) + abs(pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1)]
            half = sum(segl) / 2
            mx, my = pts[-1]
            for i, L in enumerate(segl):
                if half <= L or i == len(segl) - 1:
                    t = half / L if L else 0
                    mx = pts[i][0] + (pts[i+1][0]-pts[i][0]) * t
                    my = pts[i][1] + (pts[i+1][1]-pts[i][1]) * t
                    break
                half -= L
        tw, th = text_dims(label, label_size, 2)
        if label_at is not None:
            make_text(id + "-label", label, mx - tw / 2, my - th / 2, label_size,
                      label_color or color, "center", "middle", None, 2)
        else:
            t = make_text(id + "-label", label, mx - tw / 2, my - th / 2, label_size,
                          label_color or color, "center", "middle", id, 2)
            a["boundElements"].append({"type": "text", "id": t["id"]})
    return a

# ---------------- Title ----------------
free_text("title", "Tesla In-Car Browser Interactivity Tool — Article Narration Flow", 80, 30, 36, "#1e1e1e", ff=2)
free_text("subtitle", "From the driver's voice request, through page fetch, text extraction and summarization, to text-to-speech playback — and the feedback loop back to the driver", 80, 86, 18, "#495057")

# ---------------- Zones (backgrounds) ----------------
G1, G2, G3, G4 = "grp-driver-voice", "grp-browser-pipeline", "grp-narration-audio", "grp-feedback-loop"
zone("zone-driver-voice", 40, 230, 500, 820, "#f1f8ff", "#74a9e0", [G1])
zone("zone-browser-pipeline", 640, 230, 860, 820, "#fff9f0", "#f0a35e", [G2])
zone("zone-narration-audio", 1600, 230, 440, 820, "#f1fbf4", "#69bd84", [G3])
zone("zone-feedback-loop", 40, 1170, 2000, 370, "#faf7ff", "#a88be0", [G4])

# ---------------- Component boxes ----------------
driver = box("driver", 90, 360, 400, 210,
    "Driver / User\n\nIn-car voice command:\n\"Open this article and\nread it to me\"\n+ follow-up questions", "driver", [G1], 20)
grok = box("grok", 90, 730, 400, 220,
    "Grok Voice Assistant\n\nReceives voice request\nIntent recognition\nDispatches browser\ninteractivity tool", "grok", [G1], 20)

browser = box("browser", 680, 350, 370, 210,
    "Tesla In-Car\nBrowser App\n\nOpens target URL\nRenders web page\nKeeps active tab / DOM state", "browser", [G2], 20)
dom = box("dom", 1090, 350, 370, 210,
    "Page Fetch &\nDOM Processor\n\nFetches page content\nStrips ads / nav / boilerplate\nExtracts article structure", "dom", [G2], 20)
extract = box("extract", 880, 720, 400, 230,
    "Text Extraction &\nSummarization Engine\n\nCleans article text\nChunks narration segments\nSummarizes / adapts\nfor listening", "extract", [G2], 20)

tts = box("tts", 1635, 350, 370, 210,
    "Text-to-Speech (TTS)\nSynthesis\n\nConverts narration script\ninto streaming\nspeech audio", "tts", [G3], 20)
audio = box("audio", 1635, 720, 370, 230,
    "Car Audio System\n& Speakers\n\nPlays narration through\ncabin speakers\nPlayback state:\nplay / pause / skip / speed", "audio", [G3], 20)

fctx = box("feedback-context", 110, 1230, 540, 210,
    "Article Context Store\n\nExtracted article text + narration\nsegments kept as context, so Grok\ncan answer \"ask a question about\nthe article\" or \"summarize this section\"", "context", [G4], 18, dashed=True)
fctl = box("feedback-controls", 760, 1230, 1200, 210,
    "Driver Feedback & Controls  (voice via Grok, or on-screen browser tap)\n\n\"pause\" / \"resume\"  →  Grok toggles playback state on the car audio system\n\"skip ahead\"  →  Grok jumps to the next narration segment\n\"summarize this section\"  →  Grok asks the Summarization Engine for a shorter script, then re-synthesizes\n\"ask a question about the article\"  →  Grok answers from the Article Context Store, spoken via TTS",
    ("#ffffff", "#845ef7"), [G4], 18)

# ---------------- Zone titles (free text) ----------------
free_text("zt-1", "1 · Driver & Voice Input", 64, 252, 22, "#1864ab")
free_text("zt-2", "2 · Tesla In-Car Browser & Content Pipeline", 664, 252, 22, "#d9480f")
free_text("zt-3", "3 · Narration & Audio Output", 1624, 252, 22, "#2b8a3e")
free_text("zt-4", "4 · User Feedback Loop — driver hears narration, responds by voice or tap, Grok updates playback or answers from article context", 64, 1490, 22, "#6741d9")

# ---------------- Arrows (orthogonal; roundness None) ----------------
FWD = "#343a40"
FB = "#7048e8"
arrow("a-driver-grok", driver, "bottom", grok, "top", "voice request\n(speech → text)")
arrow("a-grok-browser", grok, "right", browser, "left", "tool dispatch:\nopen URL", via=[(590, 840), (590, 455)])
arrow("a-browser-dom", browser, "right", dom, "left", "page load + DOM", label_at=(1070, 325), label_size=15)
arrow("a-dom-extract", dom, "bottom", extract, "top", "clean article\nstructure", via=[(1275, 640), (1080, 640)], label_at=(1178, 672))
arrow("a-extract-tts", extract, "right", tts, "left", "narration script\n(segments)", via=[(1550, 835), (1550, 455)], label_at=(1550, 680))
arrow("a-tts-audio", tts, "bottom", audio, "top", "streaming\nspeech audio")

# Speakers -> Driver: heard narration (routed above the zones)
arrow("a-audio-driver", audio, "right", driver, "top", "heard narration + playback status  (audible feedback to driver)",
      color=FB, via=[(2070, 835), (2070, 170), (290, 170)])

# Extraction engine -> context store
arrow("a-extract-context", extract, "bottom", fctx, "top", "store extracted\narticle context", color=FB, dashed=True,
      via=[(1080, 1135), (560, 1135)], dst_frac=(560-110)/540, label_at=(700, 1112))

# Driver -> controls (follow-up voice command or on-screen tap), routed down the left margin
arrow("a-driver-controls", driver, "left", fctl, "bottom", "follow-up voice command / tap", color=FB,
      via=[(20, 465), (20, 1465), (1300, 1465)], dst_frac=(1300-760)/1200, label_size=15, label_at=(560, 1465))

# Controls -> Grok
arrow("a-controls-grok", fctl, "top", grok, "bottom", "commands\nrouted to Grok", color=FB, dashed=True,
      via=[(830, 1070), (200, 1070)], src_frac=(830-760)/1200, dst_frac=(200-90)/400, label_at=(515, 1070))

# Grok -> context store
arrow("a-grok-context", grok, "bottom", fctx, "top", "query article\ncontext", color=FB, dashed=True,
      src_frac=(380-90)/400, dst_frac=(380-110)/540)

# Controls -> audio: playback control
arrow("a-controls-audio", fctl, "top", audio, "bottom", "play / pause / skip / speed", color=FB,
      src_frac=(1820-760)/1200)

# Controls -> extraction: summarize this section
arrow("a-controls-extract", fctl, "top", extract, "bottom", "\"summarize this section\"\n→ shorter script", color=FB, dashed=True,
      src_frac=(1180-760)/1200, dst_frac=(1180-880)/400)

# ---------------- Legend ----------------
legend_y = 1565
free_text("legend-title", "Legend", 64, legend_y, 18, "#1e1e1e")
l1 = base("legend-fwd", "arrow", 150, legend_y + 12, 70, 0, FWD)
l1.update({"points": [[0, 0], [70, 0]], "lastCommittedPoint": None, "startBinding": None, "endBinding": None,
           "startArrowhead": None, "endArrowhead": "arrow", "elbowed": False})
free_text("legend-fwd-t", "Forward data flow (request → content → narration → audio)", 232, legend_y, 16, "#343a40")
l2 = base("legend-fb", "arrow", 820, legend_y + 12, 70, 0, FB, strokeStyle="dashed")
l2.update({"points": [[0, 0], [70, 0]], "lastCommittedPoint": None, "startBinding": None, "endBinding": None,
           "startArrowhead": None, "endArrowhead": "arrow", "elbowed": False})
free_text("legend-fb-t", "Feedback / control flow (driver responses, Grok playback & context actions)", 902, legend_y, 16, FB)

# white backing behind free-standing arrow labels so lines don't strike through text
_backed = []
for e in elements:
    if e["type"] == "text" and e["id"].startswith("a-") and e["id"].endswith("-label") and e["containerId"] is None:
        bg = base(e["id"] + "-bg", "rectangle", e["x"] - 6, e["y"] - 3, e["width"] + 12, e["height"] + 6, "transparent", "#ffffff")
        _backed.append(bg)
elements[:] = [e for e in elements if e not in _backed]
_first_arrow = next(i for i, e in enumerate(elements) if e["type"] == "arrow")
elements[_first_arrow:_first_arrow] = _backed

# z-order: zone backgrounds, component boxes, box labels/titles, arrows, label backings, arrow labels
def _rank(e):
    i = e["id"]
    if i.startswith("zone-"): return 0
    if e["type"] == "rectangle" and not i.endswith("-bg"): return 1
    if e["type"] == "text" and not (i.startswith("a-") and "-label" in i): return 2
    if e["type"] == "arrow": return 3
    if i.endswith("-label-bg"): return 4
    return 5
elements.sort(key=_rank)

scene = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": elements,
    "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"},
    "files": {},
}
with open("tesla-browser-article-narration.excalidraw", "w") as f:
    json.dump(scene, f, indent=2)
print("wrote", len(elements), "elements")
