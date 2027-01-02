"""Builds the 3D foods of the app: python make.py apple banana ...   (no name = all)
--draft = small quick picture only, --model = only the 3D model, --photo = only the picture

Output: out/<id>.glb (raw model), out/<id>.png (picture) and out/<id>.json (sources). pack.mjs and pictures.py bring them into the website.
"""
import importlib, json, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
from kit import *

OUT = os.environ.get("FOOD_OUT", f"{HERE}/out")
import scanned, grown, dishes  # noqa: E402  each module registers its recipes


def build(i, draft=False, spp=None, model=True, photo=True):
    f, view = RECIPES[i]; t = time.time(); reset(sum(map(ord, i))); r = f(i) if f.__code__.co_argcount else f(); body, glass = r if isinstance(r, tuple) else (r, None)
    body = join(body if isinstance(body, list) else [body], "body"); glass = join(glass if isinstance(glass, list) else [glass], "glass") if glass else None
    lo, hi = box(body); c = (lo + hi) / 2; z = min(float(lo[2]), float(box(glass)[0][2]) if glass else 9e9)
    for o in (body, glass):
        if o: o.data.transform(Matrix.Translation(V((-float(c[0]), -float(c[1]), -z))))
    use_tint(body); objs = [o for o in (body, glass) if o]; os.makedirs(OUT, exist_ok=True)
    if photo: picture(f"{OUT}/{i}{'_d' if draft else ''}.png", objs, px=320 if draft else 512, spp=spp or (20 if draft else 56 if glass else 26), **view)
    if model and not draft:
        shadow, light = soft_shadows(body, glass); export(f"{OUT}/{i}.glb", body, light, shadow, glass)
        json.dump(list(used.values()), open(f"{OUT}/{i}.json", "w"), ensure_ascii=False)
    n = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons); lo, hi = box(body)
    print(f"OK {i:16s} {n:6d} triangles  {time.time() - t:5.1f}s  {[u['name'][:26] for u in used.values()]}", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]; draft = "--draft" in a; ids = [x for x in a if not x.startswith("-")] or list(RECIPES)
    for i in ids:
        try: build(i, draft, model='--photo' not in a, photo='--model' not in a)
        except Exception: print("FAIL", i); traceback.print_exc()
