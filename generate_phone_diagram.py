#!/usr/bin/env python3
"""Generate phone-voice-agent-article-narration.excalidraw"""
import json, random, time
from PIL import ImageFont

random.seed(20261223)
NOW = int(time.time() * 1000)
elements = []

PAL = {
    "user":    ("#d0ebff", "#1971c2"),
    "agent":   ("#e5dbff", "#6741d9"),
    "tool":    ("#fff4e6", "#e8590c"),
    "browser": ("#ffe8cc", "#e8590c"),
    "webview": ("#ffd8a8", "#d9480f"),
    "dom":     ("#fff3bf", "#f08c00"),
    "extract": ("#ffec99", "#e67700"),
    "tts":     ("#d3f9d8", "#2f9e44"),
    "audio":   ("#c3fae8", "#0ca678"),
    "context": ("#f8f0fc", "#9c36b5"),
    "note":    ("#fff9db", "#f59f00"),
}
INK = "#1e1e1e"
FWD = "#343a40"
FB = "#7048e8"

_fonts = {}
def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", size)
    return _fonts[size]

def text_dims(text, size, ff=2):
    lines = text.split("\n")
    w = max(font(size).getlength(l) for l in lines) * 1.03  # small safety margin
    h = len(lines) * size * 1.25
    return w, h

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
    elements.append(e)
    return e

def make_text(id, text, x, y, size, color=INK, align="center", valign="middle",
              container=None, ff=2, groups=()):
    w, h = text_dims(text, size, ff)
    e = base(id, "text", x, y, w, h, color)
    e.update({
        "fontSize": size, "fontFamily": ff, "text": text, "originalText": text,
        "textAlign": align, "verticalAlign": valign, "containerId": container,
        "autoResize": True, "lineHeight": 1.25,
    })
    e["groupIds"] = list(groups)
    return e

def free_text(id, text, x, y, size, color=INK, align="left", ff=2, groups=()):
    w, h = text_dims(text, size, ff)
    if align == "center":
        x = x - w / 2
    return make_text(id, text, x, y, size, color, align, "top", None, ff, groups)

def box(id, x, y, w, h, label, pal, groups, size=20, dashed=False, stroke_w=2, label_dy=0):
    fill, stroke = PAL[pal] if isinstance(pal, str) else pal
    r = base(id, "rectangle", x, y, w, h, stroke, fill, strokeWidth=stroke_w,
             strokeStyle="dashed" if dashed else "solid", roundness={"type": 3})
    r["groupIds"] = list(groups)
    if label:
        tw, th = text_dims(label, size)
        t = make_text(id + "-label", label, x + (w - tw) / 2, y + (h - th) / 2 + label_dy, size,
                      INK, "center", "middle", id, 2, groups)
        r["boundElements"].append({"type": "text", "id": t["id"]})
    return r

def zone(id, x, y, w, h, fill, stroke, groups):
    r = base(id, "rectangle", x, y, w, h, stroke, fill, strokeWidth=2,
             strokeStyle="dashed", roundness={"type": 3})
    r["groupIds"] = list(groups)
    return r

def side_point(shape, side, frac=0.5):
    x, y, w, h = shape["x"], shape["y"], shape["width"], shape["height"]
    return {
        "top": (x + w * frac, y), "bottom": (x + w * frac, y + h),
        "left": (x, y + h * frac), "right": (x + w, y + h * frac),
    }[side]

def arrow(id, src, src_side, dst, dst_side, label=None, color=FWD,
          dashed=False, via=None, src_frac=0.5, dst_frac=0.5, label_size=16,
          label_at=None, src_gap=0, dst_gap=0):
    sx, sy = side_point(src, src_side, src_frac)
    ex, ey = side_point(dst, dst_side, dst_frac)
    # optional gaps so an arrow can stop at a container edge / start outside
    off = {"top": (0, -1), "bottom": (0, 1), "left": (-1, 0), "right": (1, 0)}
    sx += off[src_side][0] * src_gap; sy += off[src_side][1] * src_gap
    ex += off[dst_side][0] * dst_gap; ey += off[dst_side][1] * dst_gap
    pts = [(sx, sy)] + list(via or []) + [(ex, ey)]
    rel = [[px - sx, py - sy] for px, py in pts]
    xs = [p[0] for p in rel]; ys = [p[1] for p in rel]
    a = base(id, "arrow", sx, sy, max(xs) - min(xs), max(ys) - min(ys), color,
             strokeWidth=2, strokeStyle="dashed" if dashed else "solid")
    a.update({
        "points": rel, "lastCommittedPoint": None,
        "startBinding": {"elementId": src["id"], "focus": 0, "gap": 1},
        "endBinding": {"elementId": dst["id"], "focus": 0, "gap": 1},
        "startArrowhead": None, "endArrowhead": "arrow", "elbowed": False,
    })
    src["boundElements"].append({"type": "arrow", "id": id})
    dst["boundElements"].append({"type": "arrow", "id": id})
    if label:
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
        tw, th = text_dims(label, label_size)
        if label_at is not None:
            make_text(id + "-label", label, mx - tw / 2, my - th / 2, label_size, color, "center", "middle", None, 2)
        else:
            t = make_text(id + "-label", label, mx - tw / 2, my - th / 2, label_size, color, "center", "middle", id, 2)
            a["boundElements"].append({"type": "text", "id": t["id"]})
    return a

def legend_arrow(id, x, y, color, dashed=False):
    a = base(id, "arrow", x, y, 70, 0, color, strokeStyle="dashed" if dashed else "solid")
    a.update({"points": [[0, 0], [70, 0]], "lastCommittedPoint": None, "startBinding": None,
              "endBinding": None, "startArrowhead": None, "endArrowhead": "arrow", "elbowed": False})
    return a

def finish(path, backing_zone_fill=None):
    # white backing behind free-standing arrow labels so lines don't strike through text
    backed = []
    for e in list(elements):
        if e["type"] == "text" and e["id"].startswith("a-") and e["id"].endswith("-label"):
            backed.append(base(e["id"] + "-bg", "rectangle", e["x"] - 6, e["y"] - 3, e["width"] + 12, e["height"] + 6,
                               "transparent", "#ffffff"))
    elements[:] = [e for e in elements if e not in backed] + backed

    def rank(e):
        i = e["id"]
        if i.startswith("zone-"): return 0
        if e["type"] == "rectangle" and not i.endswith("-bg"): return 1
        if e["type"] == "text" and not (i.startswith("a-") and "-label" in i): return 2
        if e["type"] == "arrow": return 3
        if i.endswith("-label-bg"): return 4
        return 5
    elements.sort(key=rank)
    scene = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
             "elements": elements, "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"}, "files": {}}
    with open(path, "w") as f:
        json.dump(scene, f, indent=2)
    print("wrote", path, len(elements), "elements")

# ======================= Layout =======================
G1, GA, G2, G3, G4, GN = ("grp-user-voice-call", "grp-voice-agent", "grp-phone-content-pipeline",
                         "grp-narration-audio", "grp-feedback-loop", "grp-design-differences")

free_text("title", "Phone Voice-Call Article Narration Flow", 60, 30, 36, INK)
free_text("subtitle", "A refined concept derived from the Tesla in-car browser article narration flow, adapted for a smartphone voice-call agent", 60, 86, 18, "#495057")

# Zones
zone("zone-user-voice-call", 40, 250, 400, 780, "#f1f8ff", "#74a9e0", [G1])
zone("zone-phone-content-pipeline", 900, 200, 940, 830, "#fff9f0", "#f0a35e", [G2])
zone("zone-narration-audio", 1880, 250, 440, 780, "#f1fbf4", "#69bd84", [G3])
zone("zone-feedback-loop", 40, 1140, 2280, 320, "#faf7ff", "#a88be0", [G4])

# Components
user = box("user", 70, 420, 340, 330,
    "User on a Phone\nVoice Call\n\nCan say:\n\"pause\" / \"resume\"\n\"skip ahead\"\nask side questions\nabout the article\n\"open it in my browser\"", "user", [G1], 20)

agent = box("voice-agent", 490, 420, 360, 360,
    "Voice Agent\n(model-agnostic)\n\ne.g. Grok voice agent or\nopen-source STT/TTS stack\n\nReceives voice request\nIntent recognition\nDispatches browser\ninteractivity tool\nManages barge-in &\ncontinuous narration\nwith turn-taking", "agent", [GA], 18, stroke_w=3)

tool = box("browser-tool", 930, 290, 880, 310, None, "tool", [G2], stroke_w=2)
optA = box("browser-option-a", 955, 360, 400, 210,
    "Option A\nPhone's Default Browser\n\nControlled through an\naccessibility /\nautomation layer", "browser", [G2], 18)
optB = box("browser-option-b", 1385, 360, 400, 210,
    "Option B\nEmbedded Web View\n\nRuns inside the agent app\nDirect DOM access\nfor the agent", "webview", [G2], 18)

dom = box("dom", 930, 720, 410, 230,
    "Page Fetch &\nDOM Processor\n\nFetches page content\nStrips ads / nav /\nboilerplate\nExtracts article structure", "dom", [G2], 20)
extract = box("extract", 1400, 720, 410, 230,
    "Text Extraction &\nSummarization Engine\n\nCleans article text\nChunks narration segments\nSummarizes / adapts\nfor listening", "extract", [G2], 20)

tts = box("tts", 1910, 340, 380, 260,
    "Text-to-Speech (TTS)\nSynthesis\n\nConverts narration script\ninto streaming speech audio\nMixed into the voice\ncall audio channel\n(not the media channel)", "tts", [G3], 18)
speaker = box("speaker", 1910, 720, 380, 230,
    "Phone Speaker /\nEarpiece\n\nPlays narration in the call\nPlayback state:\nplay / pause / skip / speed", "audio", [G3], 20)

fctx = box("feedback-context", 80, 1200, 560, 220,
    "Article Context Store\n\nExtracted article text +\nnarration segments with\naudio timings, enabling\nside questions and\nsection summaries", "context", [G4], 18, dashed=True)
fctl = box("feedback-controls", 720, 1200, 1560, 220,
    "Phone User Feedback & Controls  (voice commands during the call)\n\n\"pause\" / \"resume\"  →  Voice Agent toggles playback state on the phone speaker / earpiece\n\"skip ahead\"  →  Voice Agent jumps to the next narration segment (using stored audio timings)\n\"summarize this section\"  →  Voice Agent asks the Summarization Engine for a shorter script, then re-synthesizes\nside question about the article  →  Voice Agent answers from the Article Context Store, spoken via TTS\n\"open it in my browser\"  →  Voice Agent has the Browser Interactivity Tool open the article on screen",
    ("#ffffff", "#845ef7"), [G4], 18)

# Zone / component titles
free_text("zt-1", "1 · User & Voice Call", 64, 272, 22, "#1864ab", groups=[G1])
free_text("zt-agent", "Central Component", 670, 330, 20, "#6741d9", align="center", groups=[GA])
free_text("zt-2", "2 · Phone Agent & Content Pipeline", 924, 222, 22, "#d9480f", groups=[G2])
free_text("zt-3", "3 · Narration & Audio Output", 1904, 272, 22, "#2b8a3e", groups=[G3])
free_text("zt-4", "4 · User Feedback Loop — user hears narration in the call, responds by voice (incl. barge-in), agent updates playback or answers from article context", 64, 1152, 20, "#6741d9", groups=[G4])
free_text("tool-title", "Browser Interactivity Tool — two implementation options", 1370, 306, 20, "#d9480f", align="center", groups=[G2])

# ---------------- Forward flow (solid) ----------------
arrow("a-agent-tool", agent, "right", tool, "left", "dispatch browser\ninteractivity tool", via=[(875, 600), (875, 445)], dst_frac=(445-290)/310, label_at=(990, 655))
arrow("a-tool-dom", tool, "bottom", dom, "top", "page content\n+ DOM", src_frac=(1135-930)/880, label_at=(1135, 665))
arrow("a-dom-extract", dom, "right", extract, "left", "clean article structure", label_at=(1370, 700), label_size=15)
arrow("a-extract-tts", extract, "right", tts, "left", "narration script\n(segments)", via=[(1860, 835), (1860, 470)], label_at=(1860, 660))
arrow("a-tts-speaker", tts, "bottom", speaker, "top", "streaming\nspeech audio")

# ---------------- Feedback / control flow (dashed) ----------------
arrow("a-user-agent", user, "right", agent, "left", "voice request\n(speech to text)", dashed=True, color=FB, src_frac=(600-420)/330, label_at=(450, 385))

# speaker -> user: heard narration, routed above the zones
arrow("a-speaker-user", speaker, "right", user, "top", "heard narration + playback status  (audible feedback in the call)",
      dashed=True, color=FB, via=[(2350, 835), (2350, 160), (240, 160)])

# user -> agent follow-ups: routed along the bottom
arrow("a-user-controls", user, "left", fctl, "bottom", "follow-up voice commands / barge-in", dashed=True, color=FB,
      via=[(20, 585), (20, 1435), (1500, 1435)], dst_frac=(1500-720)/1560, label_at=(760, 1435))

# controls -> agent
arrow("a-controls-agent", fctl, "top", agent, "bottom", "commands routed\nback through agent", dashed=True, color=FB,
      src_frac=(780-720)/1560, dst_frac=(780-490)/360, label_at=(780, 1112))

# agent <-> context store
arrow("a-extract-context", extract, "bottom", fctx, "top", "store article text\n+ segments & timings", dashed=True, color=FB,
      via=[(1605, 1070), (560, 1070)], dst_frac=(560-80)/560, label_at=(1180, 1070))
arrow("a-agent-context", agent, "bottom", fctx, "top", "query article\ncontext", dashed=True, color=FB,
      src_frac=(600-490)/360, dst_frac=(360-80)/560, via=[(600, 1095), (360, 1095)], label_at=(480, 1095))

# controls -> playback
arrow("a-controls-speaker", fctl, "top", speaker, "bottom", "play / pause / skip / speed", dashed=True, color=FB,
      src_frac=(2100-720)/1560)
# controls -> summarization
arrow("a-controls-extract", fctl, "top", extract, "bottom", "\"summarize this section\"\n→ shorter script", dashed=True, color=FB,
      src_frac=(1700-720)/1560, dst_frac=(1700-1400)/410, label_at=(1700, 1040))

# ---------------- Design-difference callouts ----------------
free_text("notes-title", "Key design differences from the Tesla in-car version", 60, 1490, 20, "#e67700", groups=[GN])
notes = [
    ("note-1", "1 · Separate apps\nAgent & browser are separate apps\ncoordinating, rather than\none appliance."),
    ("note-2", "2 · Call-channel audio\nTTS audio mixes into the voice\ncall channel, not the media channel,\navoiding ducking conflicts."),
    ("note-3", "3 · Direct DOM access\nThe embedded web view option\ngives the agent direct\nDOM access."),
    ("note-4", "4 · Barge-in\nContinuous narration with barge-in\nand turn-taking, rather than\nturn-only interaction."),
]
for i, (nid, txt) in enumerate(notes):
    box(nid, 60 + i * 570, 1525, 540, 140, txt, "note", [GN], 17)

# ---------------- Legend ----------------
ly = 1700
free_text("legend-title", "Legend", 64, ly, 18, INK)
legend_arrow("legend-fwd", 150, ly + 12, FWD)
free_text("legend-fwd-t", "Solid arrows: forward data flow (dispatch → content → narration script → speech audio)", 232, ly, 16, FWD)
legend_arrow("legend-fb", 1080, ly + 12, FB, dashed=True)
free_text("legend-fb-t", "Dashed arrows: feedback / control flow (voice requests, user commands, context & playback control)", 1162, ly, 16, FB)

finish("phone-voice-agent-article-narration.excalidraw")

