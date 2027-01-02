"""Collects the source of every scan into frontend/src/credits.json, which the page /credits shows.   python credits.py <folder with the .json files of make.py, hero.py and kitchen.py> ..."""
import glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
names = {f["id"]: f["name"].split(" (")[0] for f in json.load(open(f"{ROOT}/backend/app/data/foods.json", encoding="utf8"))}
rows = {}
for folder in sys.argv[1:]:
    for path in sorted(glob.glob(f"{folder}/*.json")):
        key = os.path.basename(path)[:-5]
        for x in json.load(open(path, encoding="utf8")):
            r = rows.setdefault(x["url"], dict(name=x["name"][:1].upper() + x["name"][1:], by=x["by"], licence=x["licence"], url=x["url"], used=[]))
            use = "Kitchen" if key == "kitchen" else None if key == "hero" else names[key]
            if use and use not in r["used"]: r["used"].append(use)
extra = dict(name="Studio small 09 (light)", by="Poly Haven", licence="CC0", url="https://polyhaven.com/a/studio_small_09", used=["All 3D foods"]); rows[extra["url"]] = extra
for r in rows.values():
    if not r["used"]: r["used"] = ["Login page"]
out = sorted(rows.values(), key=lambda r: (r["licence"] == "CC0", r["by"].lower() not in ("tong wu et al.",), r["name"].lower()))
json.dump(out, open(f"{ROOT}/frontend/src/credits.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
print(len(out), "sources")
