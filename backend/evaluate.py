"""Reproduces every number in the report's evaluation chapter. Usage: python evaluate.py  -> evaluation_results.json"""
import json, random, statistics as st, sys, time
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "tests")]
from app.modules.ai_search.search import Problem, a_star, beam_search, brute_force
from app.modules.expert_system.knowledge_base import base_facts, foods
from app.modules.expert_system.nutrients import DIETS, GOALS, requirements
from app.modules.expert_system.rule_base import RULES
from app.modules.image_recognition.vision import recognise
from app.modules.meal_planning.planner import make_plan
from app.modules.nlp_assistant.training_data import TRAIN
from app.modules.nlp_assistant.understanding import understand
from app.modules.reasoning.engine import BackwardChainer, forward_chain
from app.modules.robotics import simulation as robot
from nlp_testset import ENTITIES, TESTSET
R, ids = {}, list(foods())

rows = []
for n, k in ((10, 3), (14, 4), (18, 4), (20, 5), (22, 5)):
    b_n, a_n, b_t, a_t, bm_t, gap, same = [], [], [], [], [], [], 0
    for s in range(20):
        rnd = random.Random(s)
        t = dict(kcal=rnd.uniform(400, 900), protein=rnd.uniform(18, 50), carbs=rnd.uniform(40, 110), fat=rnd.uniform(10, 32))
        p = Problem(rnd.sample(ids, n), t, k, floors=dict(fiber=9), caps=dict(sodium=800))
        b, a, m = brute_force(p), a_star(p), beam_search(p, 40)
        same += abs(b["best"]["cost"] - a["best"]["cost"]) < 1e-6
        b_n.append(b["evaluated"]); a_n.append(a["evaluated"]); b_t.append(b["ms"]); a_t.append(a["ms"]); bm_t.append(m["ms"]); gap.append(m["best"]["cost"] - b["best"]["cost"])
    rows.append(dict(foods=n, per_meal=k, combinations=b_n[0], a_star_states=round(st.mean(a_n)), fewer_percent=round(100 * (1 - st.mean(a_n) / b_n[0]), 1), brute_ms=round(st.mean(b_t), 1), a_star_ms=round(st.mean(a_t), 1), beam_ms=round(st.mean(bm_t), 1), beam_gap=round(st.mean(gap), 3), same_optimum=f"{same}/20"))
R["search"] = rows

agree = total = 0; tf, tb = [], []
for g in GOALS:
    for d in DIETS:
        for a in ([], ["nuts"], ["dairy", "gluten"]):
            f = list(base_facts()) + [("goal", "user", g), ("diet", "user", d), ("intake_pct", "user", "protein", 35), ("intake_pct", "user", "iron", 50)] + [("avoids", "user", x) for x in a]
            t0 = time.perf_counter(); fw = forward_chain(f, RULES); t1 = time.perf_counter()
            bw = BackwardChainer(f, RULES).ask(("recommend", "user", "?f", "?n")); t2 = time.perf_counter()
            tf.append(t1 - t0); tb.append(t2 - t1); total += 1
            agree += {tuple(x["goal"]): round(x["cf"], 9) for x in bw} == {x: round(fw.store.cf[x], 9) for x in fw.store.index["recommend"]}
R["reasoning"] = dict(cases=total, identical=agree, forward_ms=round(1000 * st.mean(tf), 1), backward_ms=round(1000 * st.mean(tb), 1), facts=len(base_facts()), rules=len(RULES))

wrong = [dict(question=q, expected=i, predicted=understand(q)["intent"]) for q, i in TESTSET if understand(q)["intent"] != i]
train = {l.strip().lower() for v in TRAIN.values() for l in v.split("|")}
new = [(q, i) for q, i in TESTSET if understand(q)["shape"].lower() not in train]
ent = sum({e["id"]: e.get("grams") and round(e["grams"]) for e in understand(t)["entities"] if e["type"] == "food"} == {k: v and round(v) for k, v in x.items()} for t, x, _ in ENTITIES)
t0 = time.perf_counter(); [understand(q) for q, _ in TESTSET]; dt = (time.perf_counter() - t0) / len(TESTSET)
R["nlp"] = dict(training_examples=sum(len(v.split("|")) for v in TRAIN.values()), intents=len(TRAIN), test_questions=len(TESTSET), correct=len(TESTSET) - len(wrong), wrong=wrong, new_sentence_shapes=len(new), new_shapes_correct=sum(understand(q)["intent"] == i for q, i in new), entity_sentences=len(ENTITIES), entity_correct=ent, ms_per_question=round(1000 * dt, 1))

plans = []
for g in GOALS:
    for pr in (("female", 22, 163, 58, "moderate"), ("male", 24, 178, 75, "active"), ("male", 55, 172, 92, "sedentary"), ("female", 68, 158, 62, "light")):
        for d in DIETS:
            t = requirements({**dict(zip(("sex", "age", "height_cm", "weight_kg", "activity"), pr)), "goal": g})["targets"]
            ok = [f for f in ids if not set(foods()[f]["tags"]) & set(DIETS[d]) and f != "beef_liver"]
            t0 = time.perf_counter(); m = make_plan(t, g, ok); plans.append((m, time.perf_counter() - t0, d))
E = [m["evaluation"] for m, _, _ in plans]
R["planning"] = dict(plans=len(plans), score_mean=round(st.mean(e["score"] for e in E), 1), score_min=min(e["score"] for e in E), kcal_range=[min(e["percent"]["kcal"] for e in E), max(e["percent"]["kcal"] for e in E)], protein_range=[min(e["percent"]["protein"] for e in E), max(e["percent"]["protein"] for e in E)],
    valid_action_plans=f"{sum(a['valid'] for m, _, _ in plans for a in m['actions'])}/{sum(len(m['actions']) for m, _, _ in plans)}", complete_meals=sum(not m["notes"] for m, _, _ in plans), seconds=round(st.mean(t for _, t, _ in plans), 2),
    score_by_diet={d: round(st.mean(m["evaluation"]["score"] for m, _, x in plans if x == d), 1) for d in DIETS}, often_low={n: sum(n in e["low"] for e in E) for n in sorted({x for e in E for x in e["low"]})})

runs = []; ratio = []
free = [(x, y) for x in range(robot.W) for y in range(robot.H) if (x, y) not in robot.BLOCKED]
for s in range(200):
    rnd = random.Random(s); obs = set(rnd.sample(free, rnd.randint(4, 14))) - {robot.HOME}
    runs.append(robot.simulate(rnd.sample(ids, 3), obs)["stats"])
    a, b = rnd.sample([c for c in free if c not in obs], 2); w = robot.BLOCKED | obs
    path, n = robot.a_star(a, {b}, w); d, m = robot.bfs(a, {b}, w)
    assert (path is None) == (d is None) and (not path or len(path) - 1 == d)
    if path: ratio.append(n / m)
R["robot"] = dict(kitchens=200, foods_requested=600, delivered=sum(r["collected"] for r in runs), reported_unreachable=sum(len(r["unreachable"]) for r in runs), collisions=sum(r["collisions"] for r in runs), replans=sum(r["replans"] for r in runs), shortest_paths="all", a_star_cells_vs_bfs_percent=round(100 * st.mean(ratio)))

ph = sorted((Path(__file__).parent / "tests/photos").glob("*.JPEG")); v = []
for f in ph:
    want = f.stem.split("__")[1]; t0 = time.perf_counter(); r = recognise(f.read_bytes()); top = r["candidates"][0] if r["candidates"] else None
    v.append(dict(photo=want, top=top and top["food_id"], certainty=top and top["certainty"], status=r["status"], ok=(r["status"] == "unknown") if want == "none" else top and top["food_id"] == want, s=time.perf_counter() - t0))
R["vision"] = dict(photos=len(v), correct=sum(bool(x["ok"]) for x in v), seconds=round(st.mean(x["s"] for x in v[1:]), 2), detail=[{k: x[k] for k in ("photo", "top", "certainty", "status")} for x in v])
Path(__file__).with_name("evaluation_results.json").write_text(json.dumps(R, indent=1))
R["vision"].pop("detail"); print(json.dumps(R, indent=1))
