"""SYMBOLIC KNOWLEDGE BASE - every piece of knowledge is a symbolic fact (predicate, arg1, arg2 ...).

Food facts are derived from USDA numbers with the FDA label definitions (21 CFR 101.54):
  high_in   : a serving gives at least 20% of the Daily Value
  source_of : a serving gives 10-19% of the Daily Value
"""
import json
from functools import lru_cache

from app.core.config import DATA
from .nutrients import BENEFICIAL, BODY, DIETS, GOALS, LIMITS, NUTRIENTS

PLANT_GROUPS = {"grain", "starchy", "vegetable", "fruit", "nuts"}
ANIMAL_TAGS = {"meat", "fish", "shellfish", "egg", "dairy", "animal"}


@lru_cache
def foods() -> dict:
    return {f["id"]: f for f in json.loads((DATA / "foods.json").read_text(encoding="utf-8"))}


def amount(food: dict, nutrient: str, grams: float | None = None) -> float:
    """Amount of a nutrient in `grams` of food (default: one serving). Unreported values count as 0."""
    return food["per100"].get(nutrient, 0.0) * (food["serving_g"] if grams is None else grams) / 100


def is_plant(f: dict) -> bool:
    return not (set(f["tags"]) & ANIMAL_TAGS)


@lru_cache
def base_facts() -> tuple:
    facts = []
    for f in foods().values():
        fid = f["id"]
        facts.append(("is_a", fid, f["group"]))
        if is_plant(f):
            facts.append(("plant_food", fid))
        facts += [("tag", fid, t) for t in f["tags"]]
        # Upper Limit for preformed vitamin A in adults: 3,000 µg a day (NIH ODS). Plant carotenoids do not count.
        if not is_plant(f) and amount(f, "vitamin_a") > 3000:
            facts.append(("above_upper_limit", fid, "vitamin_a"))
        for n, info in NUTRIENTS.items():
            v = amount(f, n)
            if v > 0:
                facts.append(("contains", fid, n))
            if not info["dv"]:
                continue
            pct = 100 * v / info["dv"]
            if n in BENEFICIAL:
                if pct >= 20:
                    facts.append(("high_in", fid, n))
                elif pct >= 10:
                    facts.append(("source_of", fid, n))
            elif n in LIMITS and pct >= 20:
                facts.append(("high_in_limit", fid, n))
    for n, info in NUTRIENTS.items():
        facts += [("supports", n, b) for b in info["body"]]
    facts += [("body_uses", b, n) for b, (_, _, ns) in BODY.items() for n in ns]
    facts += [("beneficial", n) for n in BENEFICIAL]
    facts += [("goal_focus", g, n) for g, (_, ns) in GOALS.items() for n in ns]
    facts += [("diet_excludes", d, t) for d, ts in DIETS.items() for t in ts]
    return tuple(facts)
