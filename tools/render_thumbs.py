"""Renders one transparent picture per food from the app's own 3D models (needs `npm run dev` and playwright)."""
import base64, io, json, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
foods = json.loads((ROOT / "backend/app/data/foods.json").read_text())
out = ROOT / "frontend/public/thumbs"; out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport=dict(width=256, height=256), device_scale_factor=1)
    for f in foods:
        if len(sys.argv) > 1 and f["id"] not in sys.argv[1:]: continue
        pg.goto(f"http://localhost:5173/render?id={f['id']}&model={f['model']}&color={f['color'][1:]}")
        pg.wait_for_function("document.title==='rendered'", timeout=30000)
        d = pg.evaluate("document.querySelector('canvas').toDataURL('image/png')")
        im = Image.open(io.BytesIO(base64.b64decode(d.split(",")[1]))).convert("RGBA")
        bb = im.getbbox(); im = im.crop(bb); s = max(im.size); c = Image.new("RGBA", (s, s)); c.paste(im, ((s - im.width)//2, (s - im.height)//2))
        c.resize((160, 160), Image.LANCZOS).save(out / f"{f['id']}.webp", quality=88)
    b.close()
print(len(list(out.glob("*.webp"))), "pictures")
