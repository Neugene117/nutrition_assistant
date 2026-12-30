"""MEAL PLANNER - goal -> requirements -> food selection (heuristic search) -> portions (local search) -> STRIPS actions -> evaluation."""
from app.modules.ai_search.search import Problem, beam_search
from app.modules.expert_system.knowledge_base import amount, foods
from app.modules.expert_system.nutrients import BENEFICIAL, GOALS, NUTRIENTS
from . import strips

SHARE = {3: {"breakfast": .28, "lunch": .38, "dinner": .34}, 4: {"breakfast": .25, "lunch": .35, "dinner": .30, "snack": .10}}
TEMPLATE = {"breakfast": (3, [{"grain", "starchy"}, {"protein", "dairy", "nuts"}, {"fruit"}]),
            "lunch": (4, [{"protein"}, {"grain", "starchy"}, {"vegetable"}]),
            "dinner": (4, [{"protein"}, {"grain", "starchy"}, {"vegetable"}]),
            "snack": (2, [{"fruit"}, {"nuts", "dairy"}])}
PORTIONS = [0.5, 1, 1.5, 2, 2.5]
MACROS = ("kcal", "protein", "carbs", "fat")


def totals(items):
    db = foods()
    return {n: round(sum(amount(db[i["food_id"]], n, i["grams"]) for i in items), 2) for n in NUTRIENTS}


def _tune_portions(ids, target, floors, caps):
    """Local search (hill climbing) on serving sizes: change one portion at a time while the cost falls."""
    db, w = foods(), [1.0] * len(ids)

    def cost(w):
        c = 0
        for n, k in (("kcal", 1.5), ("protein", 1.0), ("carbs", .5), ("fat", .7)):
            c += k * abs(sum(x * amount(db[f], n) for x, f in zip(w, ids)) - target[n]) / target[n]
        for n, t in floors.items():
            c += .4 * max(0, t - sum(x * amount(db[f], n) for x, f in zip(w, ids))) / t
        for n, t in caps.items():
            c += .8 * max(0, sum(x * amount(db[f], n) for x, f in zip(w, ids)) - t) / t
        return c + .04 * sum(abs(x - 1) for x in w)
    best, moves = cost(w), 0
    while True:
        options = [(cost(w[:i] + [p] + w[i + 1:]), i, p) for i in range(len(w)) for p in PORTIONS if p != w[i] and (p <= 1 or db[ids[i]]["group"] not in ("fat", "nuts"))]
        c, i, p = min(options)
        if c >= best - 1e-9:
            return w, best, moves
        w[i], best, moves = p, c, moves + 1


def choose_meal(meal, allowed, target, floors, caps, penalties, exclude=()):
    k, groups = TEMPLATE[meal]
    db = foods()
    pool = [f for f in allowed if meal in db[f]["meals"] and f not in exclude and db[f]["group"] not in ("sweet", "fast_food")]
    if not pool:
        return None
    k = min(k, len(pool))
    p = Problem(pool, target, k, groups, floors, caps, penalties, group_weight=6)  # a complete meal matters more than exact macros
    r = beam_search(p, 40)
    ids = r["best"]["foods"]
    portions, cost, moves = _tune_portions(ids, target, floors, caps)
    items = [dict(food_id=f, grams=round(db[f]["serving_g"] * x)) for f, x in zip(ids, portions)]
    have = {db[f]["group"] for f in ids}
    missing = [" or ".join(sorted(g)) for g in groups if not g & have]
    return dict(items=items, search=dict(algorithm=r["algorithm"], evaluated=r["evaluated"], possible=r["total"], ms=r["ms"], steps=r["steps"], portion_moves=moves), missing_groups=missing)


def action_plan(meals, pantry=None):
    """STRIPS plan for each meal in order. Without a pantry list every food is assumed to be at home."""
    db, out = foods(), []
    for meal, items in meals.items():
        ids = [i["food_id"] for i in items]
        init = [f"at_home({f})" if pantry is None or f in pantry else f"missing({f})" for f in ids]
        acts = strips.kitchen_actions(ids, meal, lambda f: db[f]["needs_cooking"])
        goal = [f"meal_ready({meal})"]
        r = strips.plan(init, goal, acts)
        ok, msg = strips.validate(init, goal, r["actions"])
        out.append(dict(meal=meal, found=r["found"], valid=ok, check=msg, cost=r["cost"], expanded=r["expanded"], generated=r["generated"], initial=r["initial"], goal=r["goal"],
                        steps=[dict(name=a.name, verb=a.verb, food=a.food, pre=sorted(a.pre), add=sorted(a.add), delete=sorted(a.delete)) for a in r["actions"]]))
    return out


def evaluate(items, targets):
    t = totals(items)
    pct = {n: round(100 * t[n] / targets[n]) for n in NUTRIENTS if targets.get(n)}
    # macro score: 100 when on target, losing a point per 1% average distance
    macro = 100 - sum(min(abs(pct[n] - 100), 100) for n in MACROS) / 4
    micro = sum(min(pct[n], 100) for n in BENEFICIAL if n in pct) / len(BENEFICIAL)
    limits = [n for n in ("sodium", "sat_fat") if pct.get(n, 0) > 100]
    score = max(0, round(.5 * macro + .5 * micro - 5 * len(limits)))
    return dict(totals=t, percent=pct, score=score, macro_score=round(macro), micro_score=round(micro),
                low=[n for n in BENEFICIAL if pct.get(n, 100) < 70], over_limits=limits)


def make_plan(targets, goal, allowed, pantry=None, snack=True, recent=(), only=None, keep=None):
    """`allowed` has already been filtered by the expert system (diet, allergies, dislikes)."""
    share = SHARE[4 if snack else 3]
    pool = [f for f in allowed if pantry is None or f in pantry]
    chosen, trace, notes = dict(keep or {}), {}, []
    focus = [n for n in GOALS[goal][1] if n in BENEFICIAL]
    for meal, s in share.items():
        if meal in chosen or (only and meal not in only):
            continue
        done = totals([i for m in chosen.values() for i in m])
        used = {i["food_id"] for m in chosen.values() for i in m}
        rest = 1 - sum(share[m] for m in chosen if m in share)
        # give this meal its share of what is still missing for the day, so later meals correct earlier ones
        target = {n: max((targets[n] - done[n]) * s / rest, targets[n] * s * .4) for n in MACROS}
        floors = {n: max((targets[n] - done[n]) * s / rest, 0) for n in dict.fromkeys(["fiber", *focus, "calcium", "iron", "vitamin_a", "vitamin_c", "potassium", "vitamin_e", "vitamin_b12", "vitamin_d"])}
        caps = {n: max((targets[n] - done[n]) * s / rest, targets[n] * s * .5) for n in ("sodium", "sat_fat")}
        pen = {f: (.9 if f in used else 0) + (.12 if f in recent else 0) for f in pool}
        r = choose_meal(meal, pool, target, {k: v for k, v in floors.items() if v > 0}, caps, pen)
        if not r:
            notes.append(f"No available food fits {meal}.")
            continue
        chosen[meal], trace[meal] = r["items"], r["search"]
        if r["missing_groups"]:
            notes.append(f"{meal.capitalize()} has no {', no '.join(r['missing_groups'])}: nothing suitable was available.")
    chosen = {m: chosen[m] for m in share if m in chosen}
    return dict(meals=chosen, search=trace, notes=notes, evaluation=evaluate([i for m in chosen.values() for i in m], targets),
                actions=action_plan(chosen, pantry))
