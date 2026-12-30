"""Recommendations = conclusions of the forward-chaining expert system, ranked by usefulness and explained by their rule chain."""
from app.modules.expert_system.knowledge_base import amount, base_facts, foods
from app.modules.expert_system.nutrients import NUTRIENTS
from app.modules.expert_system.rule_base import RULES
from app.modules.nutrition.service import user_facts
from app.modules.reasoning.engine import explain, forward_chain


# Fiber, calcium, vitamin D, potassium and iron are under-consumed by many people (Dietary Guidelines for Americans), so they count more.
PRIORITY = {"fiber": 1.5, "calcium": 1.5, "vitamin_d": 1.5, "potassium": 1.5, "iron": 1.5, "protein": 1.3, "vitamin_k": .4}


def label(x):
    x = str(x)
    if x in foods():
        return foods()[x]["name"]
    if x in NUTRIENTS:
        return NUTRIENTS[x]["name"] if x.startswith("vitamin") else NUTRIENTS[x]["name"].lower()
    return x.replace("_", " ")


def infer(s: dict):
    return forward_chain(list(base_facts()) + user_facts(s), RULES)


def allowed_foods(res) -> list[str]:
    """Foods the rules neither exclude for this user nor mark as occasional."""
    return [f for f in foods() if ("excluded", "user", f) not in res.store.cf and ("occasional", f) not in res.store.cf]


def flatten(node, out=None):
    out = [] if out is None else out
    for r in node["reasons"]:
        for b in r["because"]:
            flatten(b, out)
        line = dict(rule=r["rule"], text=r["text"][0].upper() + r["text"][1:])
        if line not in out:
            out.append(line)
    return out


def recommend(s: dict, limit=8, nutrient: str | None = None):
    res = infer(s)
    db, by_food = foods(), {}
    needs = {f[2]: cf for f, cf in res.store.cf.items() if f[0] == "needs"}
    for f in res.store.index["recommend"]:
        if nutrient is None or f[3] == nutrient:
            by_food.setdefault(f[2], []).append(f[3])
    out = []
    for fid, ns in by_food.items():
        food, score = db[fid], 0
        for n in ns:
            gap = 1 - min(s["percent"].get(n, 50), 100) / 100
            score += res.store.cf[("recommend", "user", fid, n)] * (.4 + gap) * PRIORITY.get(n, 1) * min(amount(food, n) / NUTRIENTS[n]["dv"], 1)
        score *= 1.25 if fid in s["pantry"] else 1
        score *= .75 if fid in s["recent"] else 1
        score *= .8 if any(("caution", fid, x) in res.store.cf for x in ("sodium", "sat_fat")) else 1
        ns.sort(key=lambda n: -PRIORITY.get(n, 1) * min(amount(food, n) / NUTRIENTS[n]["dv"], 1.2))
        top = ("recommend", "user", fid, ns[0])
        out.append(dict(food_id=fid, name=food["name"], group=food["group"], model=food["model"], color=food["color"], serving_label=food["serving_label"], serving_g=food["serving_g"],
                        kcal=round(amount(food, "kcal")), nutrients=[dict(id=n, name=NUTRIENTS[n]["name"], amount=round(amount(food, n), 1), unit=NUTRIENTS[n]["unit"],
                        dv_percent=round(100 * amount(food, n) / NUTRIENTS[n]["dv"])) for n in ns[:4]], certainty=round(res.store.cf[top], 2), score=round(score, 3),
                        at_home=fid in s["pantry"], reasons=flatten(explain(res, top, label)),
                        pairs=[dict(food_id=p[2], name=db[p[2]]["name"], why=res.why[p][0].rule["text"].format(f=food["name"], g=db[p[2]]["name"])) for p in res.store.index[("pair", 1, fid)]][:3]))
    out.sort(key=lambda r: -r["score"])
    # variety: at most two foods of the same group among the first results
    picked, rest, count = [], [], {}
    for r in out:
        if count.get(r["group"], 0) < 2:
            picked.append(r); count[r["group"]] = count.get(r["group"], 0) + 1
        else:
            rest.append(r)
    return dict(items=(picked + rest)[:limit], needs=[dict(id=n, name=NUTRIENTS[n]["name"], certainty=round(c, 2), percent=s["percent"].get(n)) for n, c in sorted(needs.items(), key=lambda x: -x[1])],
                basis=s["basis"], excluded=len(res.store.index["excluded"]), rules_fired=len(res.trace))
