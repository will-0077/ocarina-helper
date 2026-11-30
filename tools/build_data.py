#!/usr/bin/env python3
"""Build app/data/atlas.json from the Ocarina-Atlas open dataset (AGPL-3.0).

- Reads reference/ocarina-atlas/src/data/oot.json + i18n/zh-CN.json
- Emits a single JSON the web app loads at startup.
- Map images are NOT bundled; they are referenced as CDN URLs and loaded
  online at runtime (user's choice), with graceful fallbacks in the app.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "reference", "ocarina-atlas", "src", "data")
OUT = os.path.join(ROOT, "app", "data", "atlas.json")

# Image CDN bases tried in order by the app (first is preferred).
CDN_BASES = [
    "https://cdn.jsdelivr.net/gh/antonioalvromero/Ocarina-Atlas@main/public",
    "https://raw.githubusercontent.com/antonioalvromero/Ocarina-Atlas/main/public",
]

PLACE_ZH = {
    "kokiri": "科奇里森林", "perdido": "迷失森林", "prado": "神圣森林草地",
    "llanura": "海拉鲁平原", "lonlon": "隆隆牧场", "ciudadela": "海拉鲁城邑",
    "castillo": "海拉鲁城堡", "kakariko": "卡卡利科村", "cementerio": "墓地",
    "sendero": "死亡之山登山道", "goron": "鼓隆城", "crater": "死亡之山火山口",
    "rio": "卓拉河", "dominio": "卓拉领地", "fuente": "卓拉喷泉",
    "lago": "海利亚湖", "valle": "格鲁德峡谷", "fortaleza": "格鲁德要塞",
    "desierto": "幻影沙漠", "coloso": "沙漠巨像",
    "deku": "德库树内部", "dodongos": "多东哥洞窟", "jabu": "加卜加卜大人腹中",
    "bosque": "森之神殿", "fuego": "火之神殿", "agua": "水之神殿",
    "sombra": "影之神殿", "espiritu": "魂之神殿", "pozo": "井底",
    "hielo": "冰之洞窟", "gerudo": "格鲁德训练场", "ganon": "加农城堡",
}

REGION_ZH = {
    "Forest": "森林", "Field": "平原", "Castle": "城堡", "Mountain": "山地",
    "Zora": "卓拉", "Lake": "湖泊", "Desert": "沙漠", "Dungeon": "迷宫",
}

FLOOR_ZH = {"principal": "主地图", "nino": "少年时期", "adulto": "青年时期",
            "S1": "B1", "S2": "B2", "S3": "B3", "S4": "B4"}

CAT_ZH = {
    "chest":    {"name": "宝箱",       "icon": "chest"},
    "keyitem":  {"name": "重要物品",   "icon": "key"},
    "gs":       {"name": "黄金蜘蛛",   "icon": "skulltula"},
    "heart":    {"name": "心之碎片",   "icon": "heart-piece"},
    "container":{"name": "心之容器",   "icon": "heart-container"},
    "bottle":   {"name": "空瓶",       "icon": "bottle"},
    "fairy":    {"name": "大妖精之泉", "icon": "fairy"},
    "bean":     {"name": "魔法豆",     "icon": "bean"},
    "thought":  {"name": "妖精之语",   "icon": "thought"},
}

REQ_ZH = {
    "bugs": "瓶中虫", "bombs": "炸弹", "boomerang": "回旋镖",
    "slingshot": "妖精弹弓", "bow": "妖精之弓", "hookshot": "钩爪",
    "longshot": "长钩爪", "megaton-hammer": "百万吨锤", "iron-boots": "铁靴",
    "golden-scale": "黄金鳞片", "silver-gauntlets": "银手套",
    "lens-of-truth": "真实之镜", "ocarina": "陶笛", "sarias-song": "萨莉亚之歌",
    "song-of-storms": "风暴之歌", "epona": "艾波娜", "planted-bean": "种下的魔法豆",
    "bombchus": "炸弹鼠", "fire-arrows": "火之箭", "hover-boots": "悬浮靴",
    "silver-scale": "银鳞片", "goron-bracelet": "鼓隆手镯",
    "golden-gauntlets": "黄金手套", "mirror-shield": "镜之盾",
    "zora-tunic": "卓拉服", "deku-sticks": "德库树枝", "dins-fire": "迪恩之火",
    "blue-fire": "蓝火", "zeldas-lullaby": "塞尔达摇篮曲",
    "eponas-song": "艾波娜之歌", "suns-song": "太阳之歌",
    "song-of-time": "时之歌", "scarecrows-song": "稻草人之歌",
    "bolero-of-fire": "炎之波莱罗", "gerudo-card": "格鲁德通行证",
}

AGE_ZH = {"child": "少年", "adulto": "青年", "adult": "青年", "both": "少年/青年"}


def main():
    oot = json.load(open(os.path.join(REF, "oot.json"), encoding="utf-8"))
    zh = json.load(open(os.path.join(REF, "i18n", "zh-CN.json"), encoding="utf-8"))
    zh_places = zh.get("places", {})
    zh_items = zh.get("items", {})

    # 手工编写的宝箱/重要物品补充数据
    extra_path = os.path.join(ROOT, "app", "data", "extra-markers.json")
    extra = []
    if os.path.exists(extra_path):
        extra = json.load(open(extra_path, encoding="utf-8")).get("markers", [])

    places = []
    for p in oot["places"]:
        maps = []
        for m in p["maps"]:
            label = FLOOR_ZH.get(m["label"], m["label"])
            maps.append({
                "id": m["id"], "label": label,
                "image": m["image"],  # app prefixes with CDN base
                "aspect": m["aspect"],
            })
        places.append({
            "id": p["id"],
            "name": PLACE_ZH.get(p["id"], p["name"]),
            "nameEn": p["name"],
            "kind": p["kind"],
            "region": REGION_ZH.get(p.get("region", ""), p.get("region", "")),
            "intro": zh_places.get(p["id"], {}).get("intro", ""),
            "pin": p.get("pin"),
            "maps": maps,
            "startMap": p.get("startMap") or (maps[0]["id"] if maps else None),
        })

    markers = []
    for it in oot["items"]:
        z = zh_items.get(it["id"], {})
        reqs = []
        for r in it.get("requires", []):
            if isinstance(r, list):  # "any of" group
                reqs.append(" 或 ".join(REQ_ZH.get(x, x) for x in r))
            else:
                reqs.append(REQ_ZH.get(r, r))
        markers.append({
            "id": it["id"],
            "n": it.get("n"),
            "place": it["place"],
            "map": it["at"]["map"],
            "x": round(it["at"]["x"], 4),
            "y": round(it["at"]["y"], 4),
            "cat": it["cat"],
            "name": z.get("name") or it["name"],
            "desc": z.get("desc") or it.get("desc") or "",
            "age": AGE_ZH.get(it.get("age"), it.get("age")),
            "night": bool(it.get("night")),
            "requires": reqs,
        })

    for m in extra:
        markers.append({
            "id": m["id"],
            "n": m.get("n"),
            "place": m["place"],
            "map": m["map"],
            "x": round(m["x"], 4),
            "y": round(m["y"], 4),
            "cat": m["cat"],
            "name": m["name"],
            "desc": m.get("desc", ""),
            "age": m.get("age"),
            "night": bool(m.get("night")),
            "requires": m.get("requires", []),
        })

    atlas = {
        "meta": {
            "name": "时之笛辅助器",
            "version": "0.1.0",
            "imageBases": CDN_BASES,
            "world": oot["map"],
            "attribution": ("地图与收集品数据来自开源项目 Ocarina-Atlas / oot-remake-map（AGPL-3.0），"
                            "地图图片版权归原作者与 Nintendúo 所有，运行时联网加载。"),
        },
        "categories": [{"key": k, **v} for k, v in CAT_ZH.items()],
        "places": places,
        "markers": markers,
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    payload = json.dumps(atlas, ensure_ascii=False, separators=(",", ":"))
    json.dump(atlas, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    # 同步生成 atlas.js（window.ATLAS_DATA），供 Android file:// 环境使用
    js_out = os.path.splitext(OUT)[0] + ".js"
    with open(js_out, "w", encoding="utf-8") as f:
        f.write("window.ATLAS_DATA = " + payload + ";\n")
    size = os.path.getsize(OUT)
    n_floors = sum(len(p["maps"]) for p in places)
    print(f"OK: {len(places)} places, {n_floors} floors, {len(markers)} markers -> {OUT} ({size//1024} KB) + atlas.js")


if __name__ == "__main__":
    sys.exit(main())
