"""PERCEPTION FROM IMAGES - MobileNetV2 (ImageNet weights, ONNX) running on the CPU.

The photo is examined whole and in five overlapping crops, so a plate with several foods can give several candidates.
Class scores are mapped to foods we know and combined with an optional text hint using Bayes' rule.
Nothing is ever recorded without the user's confirmation.
"""
import io
from functools import lru_cache

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import DATA
from app.modules.expert_system.knowledge_base import foods
from app.modules.nlp_assistant.understanding import find_entities, normalise

CLASS_TO_FOOD = {954: "banana", 950: "orange", 951: "lemon", 949: "strawberry", 953: "pineapple", 948: "apple", 937: "broccoli", 936: "cabbage", 938: "cauliflower",
                 943: "cucumber", 939: "cucumber", 945: "bell_pepper", 947: "mushrooms", 987: "sweet_corn", 998: "sweet_corn", 935: "potatoes", 963: "pizza", 933: "burger",
                 930: "white_bread", 959: "pasta", 962: "beef", 941: "pumpkin", 942: "pumpkin", 960: "dark_chocolate"}
KNOWN = sorted(set(CLASS_TO_FOOD.values()))
ACCEPT, POSSIBLE = 0.60, 0.12
Image.MAX_IMAGE_PIXELS = 40_000_000


@lru_cache
def _session():
    import onnxruntime as ort
    o = ort.SessionOptions(); o.intra_op_num_threads = 2
    return ort.InferenceSession(str(DATA / "vision" / "mobilenetv2-12.onnx"), o, providers=["CPUExecutionProvider"])


@lru_cache
def _labels():
    return [l.strip().split(" ", 1)[1] for l in (DATA / "vision" / "synset.txt").read_text().splitlines()]


def _crops(img):
    w, h = img.size
    s = int(min(w, h) * .62)
    cx, cy = (w - s) // 2, (h - s) // 2
    return [("whole photo", ImageOps.fit(img, (224, 224), Image.BILINEAR))] + [(n, img.crop((x, y, x + s, y + s)).resize((224, 224), Image.BILINEAR)) for n, x, y in
            (("top left", 0, 0), ("top right", w - s, 0), ("bottom left", 0, h - s), ("bottom right", w - s, h - s), ("centre", cx, cy))]


def classify(img):
    crops = _crops(img)
    x = np.stack([np.asarray(c, dtype=np.float32) / 255 for _, c in crops])
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(0, 3, 1, 2).astype(np.float32)
    s = _session()
    z = s.run(None, {s.get_inputs()[0].name: x})[0]
    z = np.exp(z - z.max(1, keepdims=True))
    return [n for n, _ in crops], z / z.sum(1, keepdims=True)


def recognise(data: bytes, hint: str = ""):
    try:
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise ValueError("This file is not a readable image")
    if min(img.size) < 32:
        raise ValueError("The image is too small")
    regions, p = classify(img)
    like, where = {}, {}
    for r, row in enumerate(p):
        per = {}
        for c, f in CLASS_TO_FOOD.items():
            per[f] = per.get(f, 0) + float(row[c])
        for f, v in per.items():
            v *= 1 if r == 0 else .8  # a crop sees less context than the whole photo
            if v > like.get(f, 0):
                like[f], where[f] = v, regions[r]
    hinted = [e["id"] for e in find_entities(normalise(hint)) if e["type"] == "food"] if hint else []
    db, cand = foods(), []
    for f, v in like.items():
        post = v
        if hinted:  # Bayes: a named food has prior odds x5, other foods x0.7
            odds = min(v, .999) / (1 - min(v, .999)) * (5 if f in hinted else .7)
            post = odds / (1 + odds)
        if post >= .03:
            cand.append(dict(food_id=f, name=db[f]["name"], image_probability=round(v, 3), certainty=round(post, 3), region=where[f]))
    cand = sorted(cand, key=lambda c: -c["certainty"])[:6]
    strong = [c for c in cand if c["certainty"] >= POSSIBLE]
    raw = [dict(label=_labels()[i].split(",")[0], probability=round(float(p[0][i]), 3)) for i in np.argsort(-p[0])[:3]]
    if not strong:
        status, msg = "unknown", "I could not recognise a food I know in this photo. Please type the food name."
    elif strong[0]["certainty"] >= ACCEPT and len(strong) == 1:
        status, msg = "likely", f"This looks like {strong[0]['name']} ({strong[0]['certainty']:.0%} certain). Please confirm it and enter the amount."
    else:
        status, msg = "uncertain", "I see more than one possibility. Please choose the foods that are really in the photo."
    return dict(status=status, message=msg, candidates=cand, model_labels=raw, hint_used=hinted, model="MobileNetV2 (ImageNet)", recognisable=[db[f]["name"] for f in KNOWN])
