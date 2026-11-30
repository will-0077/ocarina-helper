#!/usr/bin/env python3
"""Render dungeon floor SVGs to PNG (SVG stretched to fill viewport so that
PNG pixel fraction == marker fraction), with a 10% grid + known dataset
markers drawn as anchors. For authoring chest/key-item marker coordinates."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATLAS = os.path.join(ROOT, "app", "data", "atlas.json")
REF_PUBLIC = os.path.join(ROOT, "reference", "ocarina-atlas", "public")
OUT = os.path.join(ROOT, "work", "maps")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SCALE = 2  # device scale factor for sharper renders

def intrinsic_size(svg_path):
    head = open(svg_path, encoding="utf-8").read(400)
    w = int(re.search(r'width="(\d+)"', head).group(1))
    h = int(re.search(r'height="(\d+)"', head).group(1))
    return w, h

def shot(svg_path, png_path, w, h):
    if os.path.exists(png_path):
        return
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    url = "file:///" + svg_path.replace("\\", "/")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu",
                    f"--force-device-scale-factor={SCALE}",
                    f"--screenshot={png_path}", f"--window-size={w},{h}", url],
                   check=True, capture_output=True, timeout=60)

def annotate(png_path, out_path, anchors):
    im = Image.open(png_path).convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for i in range(1, 10):
        x, y = w * i / 10, h * i / 10
        d.line([(x, 0), (x, h)], fill=(255, 80, 80), width=1)
        d.line([(0, y), (w, y)], fill=(255, 80, 80), width=1)
        d.text((x + 3, 3), f".{i}", fill=(255, 200, 60), font=font)
        d.text((3, y + 3), f".{i}", fill=(255, 200, 60), font=font)
    for a in anchors:
        x, y = a["x"] * w, a["y"] * h
        d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=(0, 255, 128), width=3)
        d.text((x + 9, y - 10), a["name"][:14], fill=(0, 255, 128), font=font)
    im.save(out_path)

def main():
    atlas = json.load(open(ATLAS, encoding="utf-8"))
    only = sys.argv[1:] or None
    for p in atlas["places"]:
        if p["kind"] != "dungeon" or not p["maps"]:
            continue
        if only and p["id"] not in only:
            continue
        for m in p["maps"]:
            svg = os.path.join(REF_PUBLIC, m["image"].lstrip("/").replace("/", os.sep))
            w, h = intrinsic_size(svg)
            png = os.path.join(OUT, p["id"], f"{m['id']}.png")
            out = os.path.join(OUT, p["id"], f"{m['id']}_grid.png")
            shot(svg, png, w, h)
            anchors = [mk for mk in atlas["markers"] if mk["place"] == p["id"] and mk["map"] == m["id"]]
            annotate(png, out, anchors)
            print("ok", p["id"], m["id"], f"{w}x{h}", f"({len(anchors)} anchors)")

if __name__ == "__main__":
    main()
