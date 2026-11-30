#!/usr/bin/env python3
"""Draw extra markers (chests=key orange, keyitems=gold star) onto the
rendered grid PNGs for visual QA. Usage: python tools/verify_markers.py [place...]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "work", "maps")

def main():
    extra = json.load(open(os.path.join(ROOT, "app", "data", "extra-markers.json"), encoding="utf-8"))["markers"]
    only = sys.argv[1:] or None
    by = {}
    for m in extra:
        if only and m["place"] not in only:
            continue
        by.setdefault((m["place"], m["map"]), []).append(m)
    for (place, floor), ms in by.items():
        src = os.path.join(OUT, place, f"{floor}.png")
        if not os.path.exists(src):
            print("skip (not rendered):", place, floor)
            continue
        dst = os.path.join(OUT, place, f"{floor}_check.png")
        grid_src = os.path.join(OUT, place, f"{floor}_grid.png")
        base = grid_src if os.path.exists(grid_src) else src
        im = Image.open(base).convert("RGB")
        w, h = im.size
        d = ImageDraw.Draw(im)
        try:
            font = ImageFont.truetype("arial.ttf", 15)
        except OSError:
            font = ImageFont.load_default()
        for m in ms:
            x, y = m["x"] * w, m["y"] * h
            color = (255, 170, 40) if m["cat"] == "chest" else (255, 230, 80)
            sym = "C" if m["cat"] == "chest" else "K"
            d.rectangle([x - 9, y - 9, x + 9, y + 9], outline=color, width=3)
            d.text((x - 5, y - 9), sym, fill=(10, 20, 30), font=font)
            d.text((x + 11, y - 8), m["name"].split("：")[-1][:8], fill=color, font=font)
        im.save(dst)
        print("check:", dst)

if __name__ == "__main__":
    main()
