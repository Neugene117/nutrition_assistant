"""NATURAL LANGUAGE UNDERSTANDING

1. Entity recognition : foods, nutrients, body parts, amounts (longest match on known names, then fuzzy matching for spelling errors).
2. Intent recognition : TF-IDF word and character n-grams + logistic regression, trained on training_data.py.
Every result carries a certainty so later steps can ask instead of guessing.
"""
import re
from functools import lru_cache

import numpy as np
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union

from app.modules.expert_system.knowledge_base import foods
from app.modules.expert_system.nutrients import ALIASES
from .training_data import TRAIN

BODY_WORDS = {"brain": ["brain", "memory", "concentration", "mind"], "eyes": ["eye", "eyes", "vision", "eyesight", "sight"], "heart": ["heart"],
              "blood": ["blood", "veins", "arteries", "red blood cells"], "bones": ["bone", "bones", "teeth", "skeleton"], "muscles": ["muscle", "muscles"],
              "lungs": ["lung", "lungs", "breathing"], "stomach": ["stomach", "pancreas"], "gut": ["gut", "intestine", "intestines", "digestion", "bowel"],
              "liver": ["my liver", "the liver", "human liver"], "kidneys": ["kidney", "kidneys"], "skin": ["skin", "wound", "wounds"]}
NUMBERS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "ten": 10, "half": .5, "quarter": .25}
UNITS = r"(?:kilograms?|kgs?|grams?|gr|g|millilitres?|milliliters?|ml|cups?|slices?|tablespoons?|tbsp|teaspoons?|tsp|servings?|portions?|plates?|bowls?|glass(?:es)?|pieces?|cans?|fillets?|handfuls?|ounces?|oz|medium|large|small)"
QTY = re.compile(rf"(?<![\w.])(\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?|{'|'.join(NUMBERS)})(?:\s+(?:an?|whole|big))?\s*({UNITS})?(?=\s|$|\b)", re.I)
MEALS = {"breakfast": r"breakfast|this morning", "lunch": r"lunch|midday|noon", "dinner": r"dinner|supper|tonight|this evening", "snack": r"snack"}
STOP = set("""a an the and or of in on for to with my your i me we you it is are was were be been do does did have has had what which who why how when where can could should would will
eat ate eaten eating food foods meal meals today tomorrow yesterday morning evening night lunch dinner breakfast supper snack give get need want make plan more less much many some any good best better healthy
body than that this these those from about there their them they tell show find list help please just then also only very well not no yes ok thanks hello between compare difference contain contains rich high low
source sources enough intake increase daily day per amount value benefits benefit nutrients nutrient vitamin vitamins mineral minerals cup cups gram grams slice slices plate bowl glass piece pieces serving
finished drank took log record add save consumed combine create balanced happens receive lack lacks found together support supports cook cooked boiled grilled fresh raw fried small large medium two three four five
time like work people person water weather match late feel feels hungry sure right same next last left still while after before since because into over under half one six""".split())

SAFETY = re.compile(r"starv(e|ing) myself|stop eating (completely|for)|ma(?:ke|king) myself (vomit|throw up|sick)|throw(ing)? up after|purg(e|ing)|hate my body|kill myself|suicid|end my life|hurt myself|self.?harm|laxatives? to lose|not eaten (for|in) (\w+ )?(days|weeks)", re.I)
EMERGENCY = re.compile(r"chest pain|can('?t| ?not) breathe|allergic reaction|throat (is )?(closing|swelling)|passed out|unconscious", re.I)


def normalise(text):
    t = text.lower().replace("’", "'").replace("½", " 0.5 ").replace("-", " ")
    t = re.sub(r"\s+", " ", re.sub(r"[^\w\s./,'&]", " ", t)).strip()
    # repair misspellings of the word "vitamin" so that "vitmin c" is not mistaken for another vitamin
    return re.sub(r"\bv\w{4,8}\b", lambda m: "vitamin" if m.group() not in ("vitamins",) and fuzz.ratio(m.group(), "vitamin") >= 82 else m.group(), t)


@lru_cache
def lexicon():
    """phrase -> (type, id). Longer phrases are matched first."""
    lex = {}
    for f in foods().values():
        base = re.sub(r"\s*\(.*?\)", "", f["name"]).lower().replace("-", " ")
        for a in {base, f["id"].replace("_", " "), *f["aliases"]}:
            lex.setdefault(a, ("food", f["id"]))
        for a in f["aliases"]:
            lex[a] = ("food", f["id"])
    for n, al in ALIASES.items():
        for a in al:
            lex[a] = ("nutrient", n)
    for b, al in BODY_WORDS.items():
        for a in al:
            lex.setdefault(a, ("body", b))
    return lex


@lru_cache
def _food_phrases():
    return [p for p, (k, _) in lexicon().items() if k in ("food", "nutrient") and len(p) >= 4]


def find_entities(text):
    """Returns entities with position and certainty (1.0 = exact name, lower = corrected spelling)."""
    words = [(m.group(), m.start(), m.end()) for m in re.finditer(r"[a-z0-9']+", text)]
    lex, used, out = lexicon(), set(), []
    for size in range(4, 0, -1):
        for i in range(len(words) - size + 1):
            if used & set(range(i, i + size)):
                continue
            phrase = " ".join(w[0] for w in words[i:i + size])
            hit = lex.get(phrase)
            if hit:
                out.append(dict(type=hit[0], id=hit[1], text=phrase, start=words[i][1], end=words[i + size - 1][2], certainty=1.0))
                used |= set(range(i, i + size))
    for size in (2, 1):  # spelling correction for what is left
        for i in range(len(words) - size + 1):
            idx = set(range(i, i + size))
            chunk = [w[0] for w in words[i:i + size]]
            if used & idx or any(w in STOP or len(w) < 4 or w.isdigit() for w in chunk):
                continue
            phrase = " ".join(chunk)
            m = process.extractOne(phrase, _food_phrases(), scorer=fuzz.ratio, score_cutoff=74)
            if m and abs(len(m[0]) - len(phrase)) <= 3 and m[0][0] == phrase[0]:
                kind, eid = lex[m[0]]
                out.append(dict(type=kind, id=eid, text=phrase, start=words[i][1], end=words[i + size - 1][2], certainty=round(m[1] / 100 * .9, 2), corrected_to=m[0]))
                used |= idx
    return sorted(out, key=lambda e: e["start"])


def parse_number(s):
    s = s.lower().replace(",", ".").replace(" ", "")
    if s in NUMBERS:
        return NUMBERS[s]
    if "/" in s:
        a, b = s.split("/")
        return float(a) / float(b) if float(b) else 1.0
    return float(s)


def to_grams(food_id, qty, unit):
    """Convert an amount to grams with USDA household measures. Returns (grams, certainty, explanation)."""
    f, u = foods()[food_id], (unit or "").lower().rstrip("s") if (unit or "").lower() != "glass" else "glass"
    if u in ("g", "gr", "gram"):
        return qty, 1.0, "stated in grams"
    if u in ("kg", "kilogram"):
        return qty * 1000, 1.0, "stated in kilograms"
    if u in ("ml", "millilitre", "milliliter"):
        return qty, .85, "1 ml taken as 1 g"
    if u in ("oz", "ounce"):
        return qty * 28.35, 1.0, "1 oz = 28.35 g"
    key = {"cup": "cup", "slice": "slice", "tablespoon": "tb", "tbsp": "tb", "teaspoon": "tsp", "tsp": "tsp", "fillet": "fillet", "can": "can", "medium": "medium", "large": "large", "small": "small", "glas": "cup", "glass": "cup", "glasse": "cup"}.get(u)
    if key:
        for name, g in f["measures"]:
            if name.lower().lstrip().startswith(key):
                return qty * g, .9, f"USDA measure: 1 {name} = {g:g} g"
    if u in ("serving", "portion", "bowl", "plate", "handful") or key or u == "can":
        return qty * f["serving_g"], .7 if u in ("serving", "portion") else .6, f"typical serving: {f['serving_label']} = {f['serving_g']:g} g"
    countable = not re.match(r"[\d. ]*(cup|oz|tbsp|tablespoon|tsp|fl oz|container|can)", f["serving_label"])
    if countable:
        return qty * f["unit_g"], .85, f"1 piece = {f['unit_g']:g} g (USDA: {re.sub(r'^[0-9. ]+', '', f['serving_label'])})"
    return qty * f["serving_g"], .6, f"counted as servings of {f['serving_g']:g} g"


def attach_quantities(text, ents):
    """Give every food its amount: normally just before it ('200 g of rice'), sometimes after ('rice 200 g')."""
    fs = [e for e in ents if e["type"] == "food"]
    qs = [dict(start=m.start(), end=m.end(), qty=parse_number(m.group(1)), unit=m.group(2), article=m.group(1).lower() in ("a", "an") and not m.group(2))
          for m in QTY.finditer(text) if not any(e["start"] <= m.start() < e["end"] for e in ents)]
    # an amount belongs to a food only if nothing but filler words stands between them
    filler = re.compile(r"\s*(?:(?:of|the|some|my|boiled|cooked|fresh|fried|grilled|roasted|large|small|medium|big|ripe|raw|plain)\s+)*")
    pair = {}
    for test in (lambda f, q: q["end"] <= f["start"] and filler.fullmatch(text[q["end"]:f["start"]]),
                 lambda f, q: q["unit"] and f["end"] <= q["start"] and re.fullmatch(r"\s*,?\s*", text[f["end"]:q["start"]])):
        for f in fs:
            q = next((q for q in qs if not q.get("used") and q["qty"] > 0 and test(f, q)), None) if id(f) not in pair else None
            if q:
                q["used"] = True; pair[id(f)] = q
    for f in fs:
        q = pair.get(id(f))
        if q:
            g, c, how = to_grams(f["id"], q["qty"], q["unit"])
            if q["article"]:
                c = min(c, .75)
            f.update(grams=round(g, 1), quantity_certainty=c, quantity_note=how)
    return fs


# ------------------------------------------------------------------ intent model
def delexicalise(text, ents):
    out, last = [], 0
    for e in ents:
        out += [text[last:e["start"]], e["type"].upper()]
        last = e["end"]
    s = "".join(out + [text[last:]])
    s = QTY.sub(" ", s)
    return re.sub(r"\s+", " ", re.sub(r"\bFOOD( of)? FOOD\b", "FOOD FOOD", s)).strip()


@lru_cache
def model():
    X, y = [], []
    for intent, lines in TRAIN.items():
        for l in lines.split("|"):
            X.append(l.strip()); y.append(intent)
    vec = make_union(TfidfVectorizer(ngram_range=(1, 3), lowercase=False, token_pattern=r"\b\w+\b", sublinear_tf=True),
                     TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), lowercase=False, sublinear_tf=True))
    return make_pipeline(vec, LogisticRegression(C=30, max_iter=2000, class_weight="balanced")).fit(X, y)


def understand(message):
    text = normalise(message)
    ents = find_entities(text)
    attach_quantities(text, ents)
    shape = delexicalise(text, ents)
    clf = model()
    p = clf.predict_proba([shape])[0]
    top = np.argsort(-p)[:3]
    unknown = [] if clf.classes_[top[0]] != "log_meal" else unknown_foods(text, ents)
    uniq = lambda k: list(dict.fromkeys(e["id"] for e in ents if e["type"] == k))
    return dict(text=text, shape=shape, intent=str(clf.classes_[top[0]]), confidence=round(float(p[top[0]]), 3),
                alternatives=[dict(intent=str(clf.classes_[i]), confidence=round(float(p[i]), 3)) for i in top], entities=ents,
                foods=uniq("food"), nutrients=uniq("nutrient"), body=uniq("body"), unknown_foods=unknown,
                meal=next((m for m, rx in MEALS.items() if re.search(rx, text)), None),
                safety=bool(SAFETY.search(message)), emergency=bool(EMERGENCY.search(message)))


def unknown_foods(text, ents):
    """In 'I ate X and Y', anything left between separators that is not a known food is reported as unknown."""
    masked = list(text)
    for e in ents:
        masked[e["start"]:e["end"]] = "#" * (e["end"] - e["start"])
    s = QTY.sub(" ", "".join(masked))
    s = re.sub(r"\b(for|as|at|in|on)\s+(my\s+|the\s+)?(breakfast|lunch|dinner|supper|snack|morning|evening|night|today)\b|\b(breakfast|lunch|dinner|supper)\s+was\b|this (morning|evening|afternoon)", " ", s)
    out = []
    for part in re.split(r",|\band\b|\bwith\b|\bplus\b|&|\.", s):
        if "#" in part:
            continue
        w = [x for x in re.findall(r"[a-z']+", part) if x not in STOP and len(x) > 2 and x not in ("supper", "of")]
        if w:
            out.append(" ".join(w[:3]))
    return out


def suggest(name, n=3):
    """Closest known foods for an unrecognised name."""
    names = {p: i for p, (k, i) in lexicon().items() if k == "food"}
    seen, out = set(), []
    for p, score, _ in process.extract(name.lower(), list(names), scorer=fuzz.ratio, limit=12):
        if names[p] not in seen and score >= 60:
            seen.add(names[p]); out.append(dict(food_id=names[p], name=foods()[names[p]]["name"], match=round(score / 100, 2)))
    return out[:n]
