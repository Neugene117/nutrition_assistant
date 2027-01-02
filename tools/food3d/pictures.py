"""Brings the pictures of make.py and hero.py into the website.   python pictures.py <out folder> [hero.png]     needs Pillow"""
import glob, os, sys
from PIL import Image
PUBLIC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../frontend/public"))
for name in ("photos", "thumbs"): os.makedirs(f"{PUBLIC}/{name}", exist_ok=True)
for path in sorted(glob.glob(f"{sys.argv[1]}/*.png")):
    key = os.path.basename(path)[:-4]
    if key.endswith("_d"): continue  # a draft
    im = Image.open(path).convert("RGBA")
    im.resize((512, 512), Image.LANCZOS).save(f"{PUBLIC}/photos/{key}.webp", quality=86, method=5); im.resize((240, 240), Image.LANCZOS).save(f"{PUBLIC}/thumbs/{key}.webp", quality=88, method=5)
if len(sys.argv) > 2: Image.open(sys.argv[2]).convert("RGBA").save(f"{PUBLIC}/hero.webp", quality=84, method=6, alpha_quality=85)
