"""Algorithm tests: each checks behaviour against an independent method or a known right answer."""
import json
import random
from itertools import combinations

import pytest

from app.modules.ai_search.search import Problem, a_star, beam_search, brute_force
from app.modules.expert_system.knowledge_base import amount, base_facts, foods
from app.modules.expert_system.nutrients import DIETS, GOALS, NUTRIENTS, requirements
from app.modules.expert_system.rule_base import RULES
from app.modules.meal_planning import strips
from app.modules.meal_planning.planner import make_plan
from app.modules.reasoning.control import decide
from app.modules.reasoning.engine import BackwardChainer, combine_cf, explain, forward_chain
from app.modules.robotics import simulation as robot

T = dict(kcal=650, protein=35, carbs=80, fat=20)


# --- data accuracy: spot values copied by hand from the USDA SR28 website listing, per 100 g
@pytest.mark.parametrize("food,nutrient,value", [("banana", "kcal", 89), ("banana", "potassium", 358), ("egg", "protein", 12.58), ("kidney_beans", "protein", 8.67), ("kidney_beans", "iron", 2.22),
    ("spinach", "iron", 2.71), ("orange", "vitamin_c", 53.2), ("milk", "calcium", 113), ("avocado", "fat", 14.66), ("white_rice", "carbs", 28.17), ("salmon", "protein", 22.10), ("lentils", "fiber", 7.9)])
def test_known_usda_values(food, nutrient, value):
    assert foods()[food]["per100"][nutrient] == pytest.approx(value, abs=.02)


def test_energy_is_consistent_with_macros():
    """Atwater check: 4/4/9 kcal per g must be close to the listed energy, which catches swapped columns."""
    for f in foods().values():
        p = f["per100"]
        est = 4 * p["protein"] + 4 * p["carbs"] + 9 * p["fat"]
        assert abs(est - p["kcal"]) <= max(25, .22 * p["kcal"]), f["id"]


# --- symbolic knowledge
def test_facts_follow_the_20_percent_rule():
    facts = set(base_facts())
    for f in foods().values():
        for n in ("protein", "iron", "calcium", "vitamin_c"):
            assert (("high_in", f["id"], n) in facts) == (amount(f, n) / NUTRIENTS[n]["dv"] >= .2)


# --- search
@pytest.mark.parametrize("seed", range(25))
def test_a_star_finds_the_brute_force_optimum(seed):
    rnd = random.Random(seed)
    t = dict(kcal=rnd.uniform(300, 1000), protein=rnd.uniform(10, 60), carbs=rnd.uniform(20, 130), fat=rnd.uniform(5, 45))
    ids = rnd.sample(list(foods()), 13)
    p = Problem(ids, t, rnd.choice([2, 3, 4]), floors=dict(fiber=9, iron=4), caps=dict(sodium=700), penalties={ids[0]: .2, ids[1]: .5})
    b, a = brute_force(p), a_star(p)
    assert a["best"]["cost"] == pytest.approx(b["best"]["cost"], abs=1e-6)
    assert a["evaluated"] < b["evaluated"]


def test_brute_force_checks_every_combination():
    p = Problem(list(foods())[:9], T, 3)
    b = brute_force(p)
    assert b["evaluated"] == 84 and b["best"]["cost"] == round(min(p.cost(c) for c in combinations(range(9), 3)), 4)


def test_beam_is_close_to_optimal():
    gaps = []
    for s in range(10):
        p = Problem(random.Random(s).sample(list(foods()), 16), T, 4)
        gaps.append(beam_search(p, 40)["best"]["cost"] - a_star(p)["best"]["cost"])
    assert min(gaps) >= -1e-6 and sum(gaps) / 10 < .05


# --- reasoning
def rec(facts):
    r = forward_chain(list(base_facts()) + facts, RULES)
    return r, set(r.store.index["recommend"])


def test_forward_example_from_the_brief():
    """IF a food is high in protein AND the user needs protein THEN recommend it."""
    r, out = rec([("intake_pct", "user", "protein", 40)])
    assert ("recommend", "user", "kidney_beans", "protein") in out
    chain = json.dumps(explain(r, ("recommend", "user", "kidney_beans", "protein")))
    assert all(x in chain for x in ('"R11"', '"R6"', '"R4"'))


def test_no_need_no_recommendation():
    assert not rec([("intake_pct", "user", "protein", 95)])[1]


def test_threshold_is_exact():
    assert rec([("intake_pct", "user", "iron", 69)])[1] and not rec([("intake_pct", "user", "iron", 70)])[1]


@pytest.mark.parametrize("diet", [d for d in DIETS if d != "none"])
def test_diets_are_never_violated(diet):
    _, out = rec([("diet", "user", diet)] + [("intake_pct", "user", n, 10) for n in NUTRIENTS])
    assert out and all(not set(foods()[f[2]]["tags"]) & set(DIETS[diet]) for f in out)


def test_allergy_blocks_food_and_pairs():
    r, out = rec([("avoids", "user", "nuts"), ("avoids", "user", "gluten"), ("intake_pct", "user", "protein", 5)])
    bad = {f for f in foods() if set(foods()[f]["tags"]) & {"nuts", "gluten"}}
    assert not {f[2] for f in out} & bad and not {p[2] for p in r.store.index["pair"]} & bad


def test_sodium_limit_holds_back_salty_food():
    hold = {f[2] for f in rec([("intake_pct", "user", "sodium", 130), ("intake_pct", "user", "calcium", 5)])[0].store.index["hold_today"]}
    assert hold == {f[1] for f in base_facts() if f[0] == "high_in_limit" and f[2] == "sodium"}


def test_liver_is_never_a_routine_recommendation():
    assert "beef_liver" not in {f[2] for f in rec([("goal", "user", "more_iron")])[1]}


@pytest.mark.parametrize("goal", GOALS)
@pytest.mark.parametrize("diet", DIETS)
def test_backward_agrees_with_forward(goal, diet):
    facts = [("goal", "user", goal), ("diet", "user", diet), ("intake_pct", "user", "protein", 30), ("avoids", "user", "soy")]
    r, out = rec(facts)
    ans = {tuple(a["goal"]): a["cf"] for a in BackwardChainer(list(base_facts()) + facts, RULES).ask(("recommend", "user", "?f", "?n"))}
    assert set(ans) == out
    for k in out:
        assert ans[k] == pytest.approx(r.store.cf[k], abs=1e-9)


def test_backward_can_fail():
    bc = BackwardChainer(list(base_facts()) + [("diet", "user", "vegan"), ("needs", "user", "protein")], RULES)
    assert bc.ask(("recommend", "user", "chicken", "protein")) == []
    assert bc.ask(("recommend", "user", "lentils", "protein"))


def test_certainty_factors():
    assert combine_cf(.6, .5) == pytest.approx(.8)
    r, _ = rec([("intake_pct", "user", "protein", 40), ("goal", "user", "build_muscle")])
    assert r.store.cf[("needs", "user", "protein")] == pytest.approx(.9 + .85 * .1)


# --- control
@pytest.mark.parametrize("s,action", [(dict(intent="log_meal", foods=["egg"], missing_quantity=["egg"]), "ask_quantity"), (dict(intent="log_meal", foods=["egg"]), "record_meal"),
    (dict(intent="log_meal", foods=["egg"], unknown_foods=["x"], missing_quantity=["egg"]), "clarify_food"), (dict(intent="make_plan", profile_complete=False), "request_profile"),
    (dict(intent="make_plan", profile_complete=True), "generate_plan"), (dict(intent="log_meal", foods=["egg"], safety=True), "give_safety_support"), (dict(intent="nutrient_function", needs_nutrient=True), "ask_nutrient")])
def test_control_strategy(s, action):
    assert decide(s)["action"] == action


# --- planning
def test_strips_plan_is_valid_and_ordered():
    ids = ["egg", "banana", "white_rice"]
    acts = strips.kitchen_actions(ids, "lunch", lambda f: foods()[f]["needs_cooking"])
    init, goal = ["at_home(egg)", "missing(banana)", "at_home(white_rice)"], ["meal_ready(lunch)"]
    r = strips.plan(init, goal, acts)
    ok, _ = strips.validate(init, goal, r["actions"])
    n = [a.name for a in r["actions"]]
    assert ok and n.index("buy(banana)") < n.index("fetch(banana)") and n.index("light_stove") < n.index("cook(egg)")
    assert r["cost"] == 1 + 1 + 5 + 3 + 3 + 3 + 3 + 1  # hands, stove, buy, fetch, prepare, cook/portion, serve, finish
    assert not strips.validate(init, goal, r["actions"][1:])[0]  # the checker notices a missing step


def test_strips_reports_impossible_goal():
    acts = strips.kitchen_actions(["egg"], "lunch", lambda f: True)
    assert not strips.plan([], ["meal_ready(lunch)"], acts)["found"]


@pytest.mark.parametrize("goal", GOALS)
@pytest.mark.parametrize("sex,age,h,w,act", [("female", 22, 163, 58, "moderate"), ("male", 24, 178, 75, "active"), ("male", 55, 172, 92, "sedentary"), ("female", 68, 158, 62, "light")])
def test_meal_plans_meet_targets(goal, sex, age, h, w, act):
    t = requirements(dict(sex=sex, age=age, height_cm=h, weight_kg=w, activity=act, goal=goal))["targets"]
    r = make_plan(t, goal, [f for f in foods() if f != "beef_liver"])
    e = r["evaluation"]
    assert set(r["meals"]) == {"breakfast", "lunch", "dinner", "snack"} and all(a["valid"] for a in r["actions"])
    assert 80 <= e["percent"]["kcal"] <= 112 and 80 <= e["percent"]["protein"] <= 125, e["percent"]
    assert e["percent"]["sodium"] <= 100 and e["score"] >= 75


def test_no_calorie_cut_when_underweight():
    p = dict(sex="female", age=20, height_cm=170, weight_kg=50, activity="light")
    assert requirements({**p, "goal": "lose_weight"})["targets"]["kcal"] == requirements({**p, "goal": "balanced"})["targets"]["kcal"]


# --- robot
@pytest.mark.parametrize("seed", range(60))
def test_robot_never_collides_and_paths_are_shortest(seed):
    rnd = random.Random(seed)
    free = [(x, y) for x in range(robot.W) for y in range(robot.H) if (x, y) not in robot.BLOCKED]
    obs = set(rnd.sample(free, rnd.randint(0, 16))) - {robot.HOME}
    a, b = rnd.sample([c for c in free if c not in obs], 2)
    path, n = robot.a_star(a, {b}, robot.BLOCKED | obs)
    d, m = robot.bfs(a, {b}, robot.BLOCKED | obs)
    assert (path is None) == (d is None) and (path is None or len(path) - 1 == d)
    r = robot.simulate(rnd.sample(list(foods()), 4), obs)
    assert r["stats"]["collisions"] == 0 and r["stats"]["collected"] + len(r["stats"]["unreachable"]) == 4
    pos = [tuple(f["pos"]) for f in r["frames"]]
    assert not set(pos) & (robot.BLOCKED | obs)
    assert all(abs(p[0] - q[0]) + abs(p[1] - q[1]) <= 1 for p, q in zip(pos, pos[1:]))


def test_robot_replans_and_reports_failure():
    r = robot.simulate(["white_rice"], [(9, 3), (9, 2), (9, 1), (10, 3)])
    assert r["stats"]["replans"] >= 1 and r["stats"]["collected"] == 1
    wall = robot.simulate(["banana"], [(1, 4), (1, 5), (1, 6), (1, 7), (0, 4), (0, 8)])
    assert wall["stats"]["unreachable"] == ["banana"]
