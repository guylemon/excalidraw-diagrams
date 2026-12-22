#!/usr/bin/env python3
import json, sys
path = sys.argv[1] if len(sys.argv) > 1 else "tesla-browser-article-narration.excalidraw"
# optional: --contain parent:child,child  (children intentionally nested inside a container box)
d = json.load(open(path))
errs = []
assert d["type"] == "excalidraw" and d["version"] == 2 and d["source"] == "https://excalidraw.com"
assert isinstance(d["elements"], list) and isinstance(d["appState"], dict) and d["files"] == {}
els = d["elements"]
ids = [e["id"] for e in els]
if len(ids) != len(set(ids)): errs.append("duplicate ids")
by = {e["id"]: e for e in els}
for e in els:
    for b in e.get("boundElements") or []:
        if b["id"] not in by: errs.append(f"{e['id']} boundElements -> missing {b['id']}")
        else:
            t = by[b["id"]]
            if b["type"] == "text" and t.get("containerId") != e["id"]:
                errs.append(f"{e['id']} bound text {b['id']} has containerId {t.get('containerId')}")
    cid = e.get("containerId")
    if cid:
        if cid not in by: errs.append(f"{e['id']} containerId missing {cid}")
        elif not any(b["id"] == e["id"] for b in by[cid].get("boundElements") or []):
            errs.append(f"{e['id']} not listed in container {cid}.boundElements")
    if e["type"] == "arrow":
        for k in ("startBinding", "endBinding"):
            b = e.get(k)
            if b:
                if b["elementId"] not in by: errs.append(f"{e['id']} {k} missing {b['elementId']}")
                elif not any(x["id"] == e["id"] for x in by[b["elementId"]].get("boundElements") or []):
                    errs.append(f"{e['id']} not listed in {b['elementId']}.boundElements")
        if not e["id"].startswith("legend"):
            if not e.get("startBinding") or not e.get("endBinding"): errs.append(f"{e['id']} unbound end")
    # bound text fits in its container
    if e["type"] == "text" and cid and by.get(cid, {}).get("type") != "arrow":
        c = by[cid]
        if e["width"] > c["width"] - 16 or e["height"] > c["height"] - 16:
            errs.append(f"text {e['id']} may overflow container {cid}: {e['width']:.0f}x{e['height']:.0f} in {c['width']}x{c['height']}")

# overlaps between component boxes (non-zone rectangles)
boxes = [e for e in els if e["type"] == "rectangle" and not e["id"].startswith("zone-") and not e["id"].endswith("-bg")]
contained = {}  # child id -> parent id
for arg in sys.argv[2:]:
    if arg.startswith("--contain="):
        parent, kids = arg[len("--contain="):].split(":")
        for k in kids.split(","):
            contained[k] = parent
def nested_ok(a, b):
    return contained.get(a["id"]) == b["id"] or contained.get(b["id"]) == a["id"]
for k, p in contained.items():
    c, pc = by[k], by[p]
    if not (pc["x"] <= c["x"] and pc["y"] <= c["y"] and c["x"] + c["width"] <= pc["x"] + pc["width"] and c["y"] + c["height"] <= pc["y"] + pc["height"]):
        errs.append(f"{k} not fully inside container {p}")
def overlap(a, b, pad=0):
    return not (a["x"] + a["width"] + pad <= b["x"] or b["x"] + b["width"] + pad <= a["x"] or
                a["y"] + a["height"] + pad <= b["y"] or b["y"] + b["height"] + pad <= a["y"])
for i, a in enumerate(boxes):
    for b in boxes[i+1:]:
        if overlap(a, b) and not nested_ok(a, b): errs.append(f"box overlap {a['id']} / {b['id']}")
# free text vs boxes
for t in [e for e in els if e["type"] == "text" and not e.get("containerId")]:
    for b in boxes:
        if overlap(t, b) and contained.get(t["id"]) != b["id"]: errs.append(f"text {t['id']} overlaps box {b['id']}")
texts = [e for e in els if e["type"] == "text"]
for i, a in enumerate(texts):
    for b in texts[i+1:]:
        if overlap(a, b): errs.append(f"text overlap {a['id']} / {b['id']}")

# arrows must not pass through component boxes they are not bound to
def segments(a):
    pts = [(a["x"] + px, a["y"] + py) for px, py in a["points"]]
    return list(zip(pts, pts[1:]))
def seg_hits_box(p, q, b, m=2):
    x0, y0, x1, y1 = b["x"] + m, b["y"] + m, b["x"] + b["width"] - m, b["y"] + b["height"] - m
    (px, py), (qx, qy) = p, q
    if abs(py - qy) < 0.5:  # horizontal
        return y0 < py < y1 and max(min(px, qx), x0) < min(max(px, qx), x1)
    if abs(px - qx) < 0.5:  # vertical
        return x0 < px < x1 and max(min(py, qy), y0) < min(max(py, qy), y1)
    return False
for a in [e for e in els if e["type"] == "arrow"]:
    bound = {a["startBinding"]["elementId"] if a.get("startBinding") else None,
             a["endBinding"]["elementId"] if a.get("endBinding") else None}
    for b in boxes:
        if b["id"] in bound: continue
        if any(contained.get(x) == b["id"] for x in bound): continue  # arrow ending on a nested child may cross its container
        for p, q in segments(a):
            if seg_hits_box(p, q, b): errs.append(f"arrow {a['id']} passes through box {b['id']}")

# arrows stay inside zones? (informational) -- components must be inside their zone
zones = {e["id"]: e for e in els if e["id"].startswith("zone-")}
groups = {"grp-driver-voice": "zone-driver-voice", "grp-browser-pipeline": "zone-browser-pipeline",
          "grp-narration-audio": "zone-narration-audio", "grp-feedback-loop": "zone-feedback-loop",
          "grp-user-voice-call": "zone-user-voice-call", "grp-phone-content-pipeline": "zone-phone-content-pipeline"}
for b in boxes:
    for g in b["groupIds"]:
        if g not in groups: continue  # groups without a zone (central agent, callouts)
        z = zones[groups[g]]
        if not (z["x"] <= b["x"] and z["y"] <= b["y"] and b["x"] + b["width"] <= z["x"] + z["width"] and b["y"] + b["height"] <= z["y"] + z["height"]):
            errs.append(f"{b['id']} not inside {z['id']}")

# z-order check
ranks = []
for e in els:
    i = e["id"]
    if i.startswith("zone-"): ranks.append(0)
    elif e["type"] == "rectangle" and not i.endswith("-bg"): ranks.append(1)
    elif e["type"] == "text" and not (i.startswith("a-") and "-label" in i): ranks.append(2)
    elif e["type"] == "arrow": ranks.append(3)
    elif i.endswith("-label-bg"): ranks.append(4)
    else: ranks.append(5)
if ranks != sorted(ranks): errs.append("z-order violation")

from collections import Counter
print("elements:", len(els), dict(Counter(e["type"] for e in els)))
print("groups:", sorted({g for e in els for g in e["groupIds"]}))
if errs:
    print("ERRORS:"); [print(" -", e) for e in errs]; sys.exit(1)
print("OK: valid JSON, unique ids, all references consistent, no box overlaps, text fits, arrows clear of unrelated boxes, z-order correct")
