"""Demonstration endpoints: each runs the real algorithm on the given input and returns its steps."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.security import current_user
from app.modules.ai_search.search import Problem, beam_search, compare
from app.modules.expert_system.knowledge_base import base_facts, foods
from app.modules.expert_system.nutrients import ALLERGENS, BENEFICIAL, DIETS, GOALS, NUTRIENTS
from app.modules.expert_system.rule_base import RULES
from app.modules.meal_planning import strips
from app.modules.nlp_assistant.understanding import suggest, understand
from app.modules.nutrition.service import food_or_404
from app.modules.reasoning.control import decide
from app.modules.reasoning.engine import BackwardChainer, FactStore, explain, forward_chain, render, satisfy
from app.modules.recommendations.service import label

router = APIRouter(prefix="/lab", tags=["AI algorithms demonstration"], dependencies=[Depends(current_user)])


class SearchIn(BaseModel):
    food_ids: list[str] = Field(min_length=3, max_length=22)
    k: int = Field(3, ge=2, le=5)
    kcal: float = Field(650, ge=100, le=2000)
    protein: float = Field(35, ge=5, le=150)
    carbs: float = Field(80, ge=5, le=300)
    fat: float = Field(20, ge=2, le=120)


@router.post("/search")
def search(b: SearchIn):
    for f in b.food_ids:
        food_or_404(f)
    if len(set(b.food_ids)) < b.k:
        raise HTTPException(422, "Choose at least as many foods as the combination size")
    p = Problem(b.food_ids, dict(kcal=b.kcal, protein=b.protein, carbs=b.carbs, fat=b.fat), b.k, floors=dict(fiber=9), caps=dict(sodium=800))
    return {**compare(p), "beam": beam_search(p, 8)}


class Case(BaseModel):
    goal: str = "balanced"
    diet: str = "none"
    avoid: list[str] = []
    intake: dict[str, float] = {}


def case_facts(c: Case):
    if c.goal not in GOALS or c.diet not in DIETS or set(c.avoid) - set(ALLERGENS) or set(c.intake) - set(NUTRIENTS):
        raise HTTPException(422, "Unknown goal, diet, allergen or nutrient")
    return [("goal", "user", c.goal), ("diet", "user", c.diet)] + [("avoids", "user", t) for t in c.avoid] + [("intake_pct", "user", n, round(v)) for n, v in c.intake.items()]


@router.post("/forward")
def forward(c: Case):
    given = case_facts(c)
    r = forward_chain(list(base_facts()) + given, RULES, trace_limit=100_000)
    rec = sorted(r.store.index["recommend"], key=lambda f: -r.store.cf[f])
    # the full run fires hundreds of rules; show those about the user first
    by_rule = {}
    for t in r.trace:
        by_rule.setdefault(t["rule"], []).append(t)
    rules = {x["id"]: x for x in RULES}
    groups = [dict(rule=k, name=v[0]["name"], fired=len(v), examples=[dict(cycle=t["cycle"], used=t["used"], adds=t["adds"], cf=t["cf"]) for t in v[:4]]) for k, v in sorted(by_rule.items(), key=lambda kv: (rules[kv[0]]["stage"], int(kv[0][1:])))]
    return dict(given=[list(g) for g in given], known_facts=len(base_facts()), derived=len(r.store.cf) - len(base_facts()) - len(given), cycles=r.cycles, fired=len(r.trace), rules=groups,
                conclusions=[dict(food=label(f[2]), nutrient=label(f[3]), cf=round(r.store.cf[f], 2)) for f in rec[:12]], total_conclusions=len(rec), explanation=explain(r, rec[0], label) if rec else None)


class BackIn(Case):
    nutrient: str = "protein"


@router.post("/backward")
def backward(c: BackIn):
    if c.nutrient not in BENEFICIAL:
        raise HTTPException(422, "Unknown nutrient")
    bc = BackwardChainer(list(base_facts()) + case_facts(c) + [("needs", "user", c.nutrient)], RULES)
    ans = bc.ask(("recommend", "user", "?food", c.nutrient))
    # cross-check: forward chaining must reach the same conclusions
    fw = forward_chain(list(base_facts()) + case_facts(c) + [("needs", "user", c.nutrient)], RULES)
    same = {tuple(a["goal"]) for a in ans} == {f for f in fw.store.index["recommend"] if f[3] == c.nutrient}
    return dict(goal=["recommend", "user", "?food", c.nutrient], trace=bc.trace[:60], visited=bc.visited, answers=[dict(food=label(a["goal"][2]), cf=round(a["cf"], 2)) for a in ans], proof=ans[0]["proofs"][0] if ans else None, agrees_with_forward=same)


@router.get("/rules")
def rules():
    plain = lambda p: "not " + plain(p[1]) if p[0] == "not" else f"{p[1]} {'<' if p[0] == 'lt' else '>'} {p[2]}" if p[0] in ("lt", "gt") else f"{p[0]}({', '.join(map(str, p[1:]))})"
    return dict(facts=len(base_facts()), foods=len(foods()), rules=[dict(id=r["id"], name=r["name"], cf=r["cf"], IF=[plain(p) for p in r["IF"]], THEN=plain(r["THEN"])) for r in RULES])


@router.get("/facts")
def facts(subject: str):
    f = food_or_404(subject)
    store = FactStore(base_facts())
    r14 = next(r for r in RULES if r["id"] == "R14")
    links = list(dict.fromkeys(render(r14, b, label) for b, _ in satisfy(r14["IF"], store, {"?f": subject})))
    return dict(food=f["name"], facts=[list(x) for x in base_facts() if len(x) > 1 and x[1] == subject and x[0] != "contains"], links=links)


class PlanIn(BaseModel):
    food_ids: list[str] = Field(min_length=1, max_length=4)
    missing: list[str] = []
    meal: str = Field("lunch", pattern="^(breakfast|lunch|dinner|snack)$")


@router.post("/planning")
def planning(b: PlanIn):
    ids = list(dict.fromkeys(b.food_ids))
    for f in ids:
        food_or_404(f)
    acts = strips.kitchen_actions(ids, b.meal, lambda f: foods()[f]["needs_cooking"])
    init, goal = [f"missing({f})" if f in b.missing else f"at_home({f})" for f in ids], [f"meal_ready({b.meal})"]
    r = strips.plan(init, goal, acts)
    ok, msg = strips.validate(init, goal, r["actions"])
    state, steps = set(init), []
    for a in r["actions"]:
        state = (state - a.delete) | a.add
        steps.append(dict(name=a.name, pre=sorted(a.pre), add=sorted(a.add), delete=sorted(a.delete), state=sorted(state)))
    return dict(initial=r["initial"], goal=r["goal"], operators=len(acts), found=r["found"], cost=r["cost"], expanded=r["expanded"], generated=r["generated"], valid=ok, check=msg, steps=steps)


class TextIn(BaseModel):
    text: str = Field(min_length=1, max_length=300)


@router.post("/uncertainty")
def uncertainty(b: TextIn):
    u = understand(b.text)
    items = []
    for e in u["entities"]:
        if e["type"] != "food":
            continue
        f, g, q = foods()[e["id"]], e.get("grams"), e.get("quantity_certainty")
        grams, qc = (g, q) if g else (f["serving_g"], .5)
        cf = e["certainty"] * qc
        spread = 0 if qc == 1 else .5 if not g else .25
        k = f["per100"]["kcal"] * grams / 100
        items.append(dict(typed=e["text"], food=f["name"], name_certainty=e["certainty"], grams=round(grams), quantity_certainty=qc, quantity_note=e.get("quantity_note") or "no amount given: one typical serving assumed",
                          certainty=round(cf, 2), kcal=round(k), kcal_low=round(k * (1 - spread)), kcal_high=round(k * (1 + spread)), decision="accept" if e["certainty"] >= .9 and g else "ask the amount" if e["certainty"] >= .9 else "confirm the food"))
    d = decide(dict(intent="log_meal", foods=u["foods"], unknown_foods=u["unknown_foods"], uncertain_foods=[i for i in items if i["name_certainty"] < .9], missing_quantity=[i for i in items if i["decision"] == "ask the amount"]))
    return dict(intent=u["intent"], confidence=u["confidence"], alternatives=u["alternatives"], shape=u["shape"], items=items, unknown=[dict(text=w, suggestions=suggest(w)) for w in u["unknown_foods"]], control=d)
