"""The trained question model: MiniLM sentence numbers + clues from the entities -> small neural network -> kind of question."""
from functools import lru_cache

import numpy as np

from app.core.config import DATA
from .encoder import encode

WEIGHTS = DATA / "qa" / "question_model.npz"
WORD = {"food": "this food", "nutrient": "this nutrient", "body": "this body part"}


def neutral(text, ents):
    """'is carrot good for skin' -> 'is this food good for this body part': the model learns the question, not the food."""
    out, last = [], 0
    for e in sorted(ents, key=lambda e: e["start"]):
        out += [text[last:e["start"]], WORD[e["type"]]]; last = e["end"]
    return " ".join("".join(out + [text[last:]]).split())


def clues(ents):
    n = {k: sum(e["type"] == k for e in ents) for k in WORD}
    return [min(n["food"], 1), n["food"] >= 2, min(n["nutrient"], 1), min(n["body"], 1), any(e.get("grams") for e in ents)]


def features(texts, neutrals, clue_rows):
    """The original sentence keeps words such as "blood sugar"; the neutral one makes all foods look alike."""
    return np.hstack([encode(texts), encode(neutrals), np.array(clue_rows, "f4") * .35])


@lru_cache
def _net():
    z = np.load(WEIGHTS, allow_pickle=False)
    return [str(c) for c in z["classes"]], [(z[f"w{i}"], z[f"b{i}"]) for i in range(int(z["layers"]))]


def classify(text, ents):
    """Returns the three most likely kinds of question with their probability."""
    classes, layers = _net()
    x = features([text], [neutral(text, ents)], [clues(ents)])
    for i, (w, b) in enumerate(layers):
        x = x @ w + b
        x = np.maximum(x, 0) if i < len(layers) - 1 else x
    p = np.exp(x[0] - x[0].max()); p /= p.sum()
    return [(classes[i], round(float(p[i]), 3)) for i in np.argsort(-p)[:3]]
