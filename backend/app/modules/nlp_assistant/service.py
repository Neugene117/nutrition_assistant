"""COMMUNICATION - understand the message, let the control strategy pick an action, run it, and answer in plain language.

Every number in an answer is read from the USDA food table or the user's own records; nothing is made up by a text generator.
"""
import re
from datetime import date, datetime

from sqlalchemy.orm import Session

from app.core.models import ChatMessage, Conversation, Meal, MealItem, User
from app.modules.ai_search.search import Problem, beam_search
from app.modules.expert_system.knowledge_base import amount, base_facts, foods
from app.modules.expert_system.nutrients import BENEFICIAL, NUTRIENTS
from app.modules.expert_system.rule_base import RULES
from app.modules.nutrition.service import analyse_food, situation, user_facts
from app.modules.reasoning.control import decide
from app.modules.reasoning.engine import BackwardChainer
from app.modules.recommendations.service import allowed_foods, infer, recommend
from app.modules.qa_model.answer import answer, fix_entities, kind_of_question, label_answer, nutrient_subject, scene, nutrient_steps
from .understanding import QTY, normalise, parse_number, to_grams, understand

EDU = "This is general education, not a medical diagnosis or treatment."
name = lambda f: foods()[f]["name"]
nn = lambda n: NUTRIENTS[n]["name"] if n.startswith("vitamin") else NUTRIENTS[n]["name"].lower()


def fmt(v, unit):
    return f"{v:,.0f} {unit}" if v >= 20 else f"{v:.1f} {unit}"


def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""


def guess_meal(h=None):
    h = datetime.now().hour if h is None else h
    return "breakfast" if 4 <= h < 11 else "lunch" if h < 16 else "dinner" if h < 23 else "snack"


# ---------------------------------------------------------------- answers
def nutrients_in_food(u, s):
    f, ns = u["foods"][0], u["nutrients"]
    fd = foods()[f]
    per = f"one serving ({fd['serving_label']}, {fd['serving_g']:g} g)"
    if ns:
        parts = [f"{nn(n)}: {fmt(amount(fd, n), NUTRIENTS[n]['unit'])}" + (f" ({100 * amount(fd, n) / NUTRIENTS[n]['dv']:.0f}% of the Daily Value)" if NUTRIENTS[n]["dv"] else "")
                 if n in fd["per100"] else f"{nn(n)}: USDA reports no value" for n in ns]
        return f"{fd['name']}, {per}:\n" + "\n".join("• " + p for p in parts) + "\nSource: USDA SR28."
    a = analyse_food(f)
    m = {x["id"]: x for x in a["nutrients"]}
    top = sorted((m[n] for n in BENEFICIAL if n not in ("protein", "fiber")), key=lambda x: -(x["dv_percent"] or 0))[:5]
    return (f"{fd['name']}, {per}, gives {m['kcal']['amount']:.0f} kcal, {m['protein']['amount']:.1f} g protein, {m['carbs']['amount']:.1f} g carbohydrate, {m['fat']['amount']:.1f} g fat"
            + (f" and {m['fiber']['amount']:.1f} g fiber" if m["fiber"]["reported"] else "") + ".\nMain vitamins and minerals:\n"
            + "\n".join(f"• {x['name']}: {fmt(x['amount'], x['unit'])} ({x['dv_percent']}% of the Daily Value)" for x in top if x["amount"]) + "\nSource: USDA SR28.")


def food_benefits(u, s):
    out = []
    for f in u["foods"][:2]:
        a = analyse_food(f)
        if a["benefits"]:
            out.append(f"{a['name']}: one serving ({a['serving_g']:g} g) is\n" + "\n".join(f"• {'High in' if b['level'] == 'high' else 'A source of'} {nn(b['nutrient'])}, which {NUTRIENTS[b['nutrient']]['function']}." for b in a["benefits"][:4]))
        else:
            out.append(f"One serving of {a['name'].lower()} gives {a['nutrients'][0]['amount']:.0f} kcal but does not reach 10% of the Daily Value for any vitamin, mineral, protein or fiber in my data.")
        if a["warnings"]:
            out.append("Keep in mind: " + a["warnings"][0])
    return "\n".join(out)


def top_sources(n, k, allowed=None):
    ok = [f for f in foods() if ("is_a", f, "sweet") not in base_facts() and foods()[f]["group"] != "fast_food" and ("above_upper_limit", f, "vitamin_a") not in base_facts() and (allowed is None or f in allowed)]
    return sorted(ok, key=lambda f: -amount(foods()[f], n))[:k]


def foods_high_in(u, s):
    """Backward chaining: start from the goal 'recommend(user, ?food, nutrient)' and prove it."""
    n = u["nutrients"][0]
    if NUTRIENTS[n]["kind"] != "benefit":
        v = top_sources(n, 5, allowed_foods(infer(s)))
        listed = join(f"{name(f).lower()} ({fmt(amount(foods()[f], n), NUTRIENTS[n]['unit'])})" for f in v)
        return f"Foods with the most {nn(n)} per serving in my data: {listed}." + (f" {NUTRIENTS[n]['name']} is something most people should limit." if NUTRIENTS[n]["kind"] == "limit" else ""), {}
    bc = BackwardChainer(list(base_facts()) + user_facts(s) + [("needs", "user", n)], RULES)
    found = [a["goal"][2] for a in bc.ask(("recommend", "user", "?f", n))]
    found.sort(key=lambda f: -amount(foods()[f], n))
    if not found:
        return f"With your diet and allergy settings I found no food that gives 10% of the Daily Value of {nn(n)} per serving.", {}
    return (f"Working backward from the goal 'more {nn(n)}', these foods fit your settings:\n" + "\n".join(f"• {name(f)}: {fmt(amount(foods()[f], n), NUTRIENTS[n]['unit'])} per serving ({100 * amount(foods()[f], n) / NUTRIENTS[n]['dv']:.0f}% DV)" for f in found[:6])
            + ("\nTip: eat plant sources with fruit rich in vitamin C, such as orange or guava, to absorb more iron." if n == "iron" else ""),
            dict(reasoning=dict(type="backward chaining", goal=f"recommend(user, ?food, {n})", goals_visited=bc.visited, steps=[t["text"] for t in bc.trace[:6]]), foods=found[:6]))


def balanced_combo(u, s):
    allowed = [f for f in allowed_foods(infer(s)) if foods()[f]["group"] not in ("sweet", "fast_food", "fat")]
    fixed = [f for f in u["foods"] if f in foods()][:2]
    t = {n: s["targets"][n] * .35 for n in ("kcal", "protein", "carbs", "fat")}
    pool = [f for f in allowed if "lunch" in foods()[f]["meals"] or f in fixed]
    k = 4
    pen = {f: (-3 if f in fixed else (0 if f in s["pantry"] else .05)) for f in set(pool) | set(fixed)}
    groups = [{"protein"}, {"grain", "starchy"}, {"vegetable"}, {"fruit"}]
    best = beam_search(Problem(fixed + pool, t, k, groups, floors={"fiber": s["targets"]["fiber"] * .35}, penalties=pen), 40)["best"]
    e = best["totals"]
    return (f"A balanced meal has a protein food, a grain or starchy food, and vegetables or fruit. My search suggests: {join(name(f).lower() for f in best['foods'])}.\n"
            f"One serving of each gives about {e['kcal']:.0f} kcal, {e['protein']:.0f} g protein, {e['carbs']:.0f} g carbohydrate and {e['fat']:.0f} g fat."), dict(foods=best["foods"])


def today_intake(u, s):
    d = s["summary"]
    if not d["meals"]:
        return "You have not recorded any meal for this day yet. "
    if u["nutrients"]:
        return "So far today:\n" + "\n".join(f"• {NUTRIENTS[n]['name']}: {fmt(d['totals'][n], NUTRIENTS[n]['unit'])}" + (f" of {fmt(d['targets'][n], NUTRIENTS[n]['unit'])} ({d['percent'][n]}%)" if n in d["targets"] else "") for n in u["nutrients"])
    low = [n for n in BENEFICIAL if d["percent"].get(n, 100) < 50]
    r = f" The calorie total is an estimate between {d['kcal_range'][0]:,} and {d['kcal_range'][1]:,} because some amounts were assumed." if d["kcal_range"] else ""
    return (f"So far today, from {len(d['meals'])} recorded meal(s):\n" + "\n".join(f"• {NUTRIENTS[n]['name']}: {fmt(d['totals'][n], NUTRIENTS[n]['unit'])} of {fmt(d['targets'][n], NUTRIENTS[n]['unit'])} ({d['percent'][n]}%)" for n in ("kcal", "protein", "carbs", "fat", "fiber"))
            + (f"\nStill under half of the target: {join(nn(n) for n in low[:6])}." if low else "") + r)


def compare_foods(u, s):
    fs = u["foods"][:3]
    ns = u["nutrients"] or ["kcal", "protein", "fiber", "iron", "calcium", "vitamin_c"]
    sizes = "; ".join(f"{name(f)}: {foods()[f]['serving_g']:g} g" for f in fs)
    L = [f"Per serving ({sizes}):"]
    for n in ns:
        v = {f: amount(foods()[f], n) for f in fs}
        L.append(f"• {NUTRIENTS[n]['name']}: " + ", ".join(f"{name(f)} {fmt(v[f], NUTRIENTS[n]['unit'])}" for f in fs))
    if len(ns) == 1:
        b = max(fs, key=lambda f: amount(foods()[f], ns[0])); L.append(f"{name(b)} has the most {nn(ns[0])} per serving.")
    else:
        L.append("Neither is simply “better”: it depends on which nutrient you need.")
    return "\n".join(L)


# ---------------------------------------------------------------- dialogue
def entry(e):
    """One food in a pending meal, with the certainty of its name and of its amount."""
    return dict(food_id=e["id"], grams=e.get("grams"), name_certainty=e["certainty"], quantity_certainty=e.get("quantity_certainty", 0), note=e.get("quantity_note"), typed=e["text"])


def save_meal(db, user, day, meal, items, source="chat"):
    m = Meal(user_id=user.id, day=day, meal_type=meal, source=source,
             items=[MealItem(food_id=i["food_id"], grams=round(i["grams"], 1), estimated=i.get("quantity_certainty", 1) < .6, certainty=round(i.get("name_certainty", 1) * i.get("quantity_certainty", 1), 2)) for i in items])
    db.add(m); db.flush()
    return m


def advance_meal(db, user, day, st, trace):
    """Moves a pending meal forward: unknown food -> uncertain name -> missing amount -> record."""
    sit = dict(intent="log_meal", foods=[i["food_id"] for i in st["items"]], unknown_foods=st["unknown"], uncertain_foods=[i for i in st["items"] if i["name_certainty"] < .9], missing_quantity=[i for i in st["items"] if not i["grams"]])
    d = decide(sit); trace["control"] = d
    if d["action"] == "clarify_food":
        w = st["unknown"][0]; st["waiting"] = "food"
        return f"I do not know the food “{w}”, so I will not guess its nutrients. Please type another name for it, or type “skip”.", st
    if d["action"] == "confirm_food":
        i = sit["uncertain_foods"][0]; st["waiting"] = "confirm_name"
        return f"You typed “{i['typed']}”. Do you mean {name(i['food_id']).lower()}?", st
    if d["action"] == "ask_quantity":
        i = sit["missing_quantity"][0]; st["waiting"] = "quantity"
        return f"How much {name(i['food_id']).lower()} did you eat? You can answer in grams, cups or pieces.", st
    if d["action"] == "record_meal":
        m = save_meal(db, user, day, st["meal"], st["items"])
        tot = {n: sum(amount(foods()[i["food_id"]], n, i["grams"]) for i in st["items"]) for n in ("kcal", "protein", "carbs", "fat")}
        est = [i for i in st["items"] if i["quantity_certainty"] < .6]
        trace["certainty"] = [dict(food=name(i["food_id"]), name=i["name_certainty"], quantity=i["quantity_certainty"], combined=round(i["name_certainty"] * i["quantity_certainty"], 2), note=i["note"]) for i in st["items"]]
        txt = f"Recorded for {st['meal']}: " + join(f"{name(i['food_id']).lower()} ({'about ' if i['quantity_certainty'] < 1 else ''}{i['grams']:.0f} g)" for i in st["items"]) + f".\n{'About ' if any(i['quantity_certainty'] < 1 for i in st['items']) else ''}{tot['kcal']:.0f} kcal, {tot['protein']:.0f} g protein, {tot['carbs']:.0f} g carbohydrate, {tot['fat']:.0f} g fat."
        if est:
            lo, hi = tot["kcal"] - .5 * sum(amount(foods()[i["food_id"]], "kcal", i["grams"]) for i in est), tot["kcal"] + .5 * sum(amount(foods()[i["food_id"]], "kcal", i["grams"]) for i in est)
            txt += f" The amount of {join(name(i['food_id']).lower() for i in est)} is assumed, so the real total may be {lo:.0f} to {hi:.0f} kcal."
        trace["meal_id"] = m.id
        return txt, None
    return "Which food did you eat?", None


def continue_dialog(st, message, u):
    """Uses the reply to fill the slot we asked for. Returns (state, note) or None when the user changed the subject."""
    t = normalise(message)
    if t in ("cancel", "stop", "forget it", "never mind", "nevermind"):
        return "cancel", None
    if st["waiting"] == "food":
        if "skip" in t:
            st["unknown"].pop(0); return st, None
        es = [e for e in u["entities"] if e["type"] == "food"]
        if es:
            st["unknown"].pop(0); st["items"] += [entry(e) for e in es]; return st, None
    elif st["waiting"] == "confirm_name":
        i = next(i for i in st["items"] if i["name_certainty"] < .9)
        es = [e for e in u["entities"] if e["type"] == "food"]
        if es and t not in ("yes", "no"):
            st["items"][st["items"].index(i)] = {**entry(es[0]), "grams": es[0].get("grams") or i["grams"], "quantity_certainty": es[0].get("quantity_certainty") or i["quantity_certainty"]}; return st, None
        if t.split()[0:1] and t.split()[0] in ("yes", "yeah", "yep", "correct", "right", "ok", "sure"):
            i["name_certainty"] = 1.0; return st, None
        if t.startswith("no"):
            st["items"].remove(i); st["unknown"].insert(0, i["typed"]); return st, None
    elif st["waiting"] == "quantity":
        i = next(i for i in st["items"] if not i["grams"])
        if any(w in t for w in ("not sure", "don't know", "dont know", "no idea", "unsure")):
            fd = foods()[i["food_id"]]
            i.update(grams=fd["serving_g"], quantity_certainty=.5, note=f"assumed one typical serving ({fd['serving_g']:g} g)"); return st, None
        # only a short statement of an amount counts; a new question must not be read as a quantity
        question = "?" in message or re.match(r"(what|which|who|why|when|where|how|is|are|do|does|can|should|tell|show)\b", t)
        other = u["nutrients"] or u["body"] or [f for f in u["foods"] if f != i["food_id"]]
        m = next((m for m in QTY.finditer(t) if m.group(2) or m.group(1) not in ("a", "an")), None)
        if m and not question and not other and parse_number(m.group(1)) > 0 and len(t.split()) <= 8:
            g, c, how = to_grams(i["food_id"], parse_number(m.group(1)), m.group(2))
            i.update(grams=g, quantity_certainty=c, note=how); return st, None
    return None


ALLERGY_NOTE = "\nI do not know your allergies or diet here, so leave out anything you must avoid."
OFFER = "Would you like me to explain the 3D view with my voice and show how this works in the body?"
YES = re.compile(r"^(yes|yeah|yep|yea|sure|ok|okay|please|go ahead|of course|explain( it)?|show me|do it|y|oui|yego|ndiyo)\b", re.I)
NO = re.compile(r"^(no|nope|not now|no thanks|later|n|non|oya|hapana)\b", re.I)
HELP = "Ask me about carrots, bananas, salmon, milk or kidney beans, about any nutrient, or about a part of the body. I answer in writing and show it on the 3D body. I can also record what you eat and plan your meals."


def make_answer(label, u, s, user, db, day, simple, trace):
    """Everything except recording a meal. Returns (text, scene, extra)."""
    if label == "greeting":
        return f"Hello {user.name.split()[0]}! How can I help you today?", None, {}
    if label == "thanks":
        return "You're welcome!", None, {}
    if label == "help":
        return HELP, None, {}
    if label == "today_intake":
        ns = [n for n in (u["nutrients"] or ["kcal", "protein", "carbs", "fat", "fiber"]) if s["summary"]["totals"].get(n)]
        steps = [x for n in ns for x in nutrient_steps(n, False, False, 2)]
        return today_intake(u, s), scene("How today's nutrients work in your body", steps, nutrient_subject(ns[0])) if ns else None, {}
    if label == "compare_foods" and len(u["foods"]) > 1:
        ns = u["nutrients"] or ["protein", "fiber", "iron", "calcium"]
        return compare_foods(u, s), scene("Where these nutrients work", [x for n in ns for x in nutrient_steps(n, False, False, 2)], nutrient_subject(ns[0])), dict(foods=u["foods"][:3])
    if label == "balanced_combo":
        t, e = balanced_combo(u, s)
        return t, None, e
    if label == "recommend":
        r = recommend(s, 4)
        text = "Based on " + (f"your intake ({r['basis']}) and your goal" if r["basis"] != "none" else "your goal") + ", these foods fit you:\n" + "\n".join(f"• {i['name']}: {join(n['name'].lower() if not n['name'].startswith('Vitamin') else n['name'] for n in i['nutrients'][:2])} ({i['nutrients'][0]['dv_percent']}% DV of {i['nutrients'][0]['name']})" for i in r["items"])
        extra = {}
        if r["items"]:
            text += f"\nWhy {r['items'][0]['name'].lower()}? " + " ".join(x["text"] for x in r["items"][0]["reasons"][:3])
            extra = dict(foods=[i["food_id"] for i in r["items"]], reasoning=dict(type="forward chaining", steps=[f"{x['rule']}: {x['text']}" for x in r["items"][0]["reasons"]]))
        return text + (ALLERGY_NOTE if simple else ""), None, extra
    text, sc = answer("overview" if label == "compare_foods" else label, u, s)
    if text is None:
        return "Please name the food, the nutrient or the part of the body you are asking about.", None, {}
    return text, sc, dict(foods=u["foods"][:3])


def plan_answer(db, user, day, s, simple):
    from app.modules.meal_planning.service import create_plan, plan_view
    v = plan_view(create_plan(db, user, day, use_pantry=len(s["pantry"]) >= 8), s["targets"])
    p = s["profile"]; known = all(p[k] for k in ("sex", "age", "height_cm", "weight_kg"))
    text = f"Here is a plan for the day (score {v['evaluation']['score']}/100):\n" + "\n".join(f"• {m['meal_type'].capitalize()}: {join(i['name'].lower() for i in m['items'])}" for m in v["meals"])
    if not simple:
        return text + "\nThese meals are only planned. Confirm each one on the Meal planner page after you eat it.", dict(open="planner", plan_id=v["id"])
    return text + ("" if known else "\nIt uses general adult targets of 2,000 kcal.") + "\nThis is only a plan. Tell me when you have eaten a meal, and I will record it." + ALLERGY_NOTE, dict(foods=list(dict.fromkeys(i["food_id"] for m in v["meals"] for i in m["items"])))


def respond(db: Session, user: User, message: str, day: date, hour: int | None = None, simple: bool = False, conv: Conversation | None = None) -> dict:
    u = fix_entities(understand(message))
    s = situation(db, user, day)
    if conv is None:
        conv = Conversation(user_id=user.id, title=re.sub(r"\s+", " ", message)[:60], state={})
        db.add(conv); db.flush()
    memory = conv.state or {}
    pending, context = memory.get("pending") or {}, memory.get("context") or {}
    trace, extra, text, waiting, sc = {}, {}, None, None, None
    urgent = u["safety"] or u["emergency"]
    label, conf, ranked, why = kind_of_question(u, context) if not urgent else ("safety", 1.0, [], "safety words")
    trace["understood"] = dict(intent=label, confidence=conf, decided_by=why, alternatives=[dict(intent=l, confidence=c) for l, c in ranked],
                               entities=[dict(type=e["type"], id=e["id"], text=e["text"], certainty=e["certainty"], grams=e.get("grams")) for e in u["entities"]], unknown=u["unknown_foods"] if label == "log_meal" else [])

    if pending.get("waiting") == "explain" and not urgent and len(message.split()) <= 7 and not (u["foods"] or u["nutrients"] or u["body"]):
        if YES.match(message.strip()):
            text, extra = "I am explaining it in the 3D view now. You can pause or stop me there.", dict(explain=True, scene=pending["scene"])
            trace["control"] = dict(action="explain_scene", reason="The user agreed to the 3D explanation.")
        elif NO.match(message.strip()):
            text, trace["control"] = "OK. Ask me anything else when you are ready.", dict(action="skip_explanation", reason="The user declined the 3D explanation.")
    elif pending.get("waiting") and pending["waiting"] != "explain" and not urgent:
        r = continue_dialog({**pending, "items": [dict(i) for i in pending["items"]], "unknown": list(pending["unknown"])}, message, u)
        if r and r[0] == "cancel":
            text, trace["control"] = "OK, I did not record anything.", dict(action="cancel", reason="The user cancelled.")
        elif r:
            trace["understood"]["used_as"] = f"answer to the question about {pending['waiting'].replace('_', ' ')}"
            text, waiting = advance_meal(db, user, date.fromisoformat(pending["day"]), r[0], trace) if r[0]["items"] or r[0]["unknown"] else ("OK, nothing was recorded.", None)

    if text is None and (pasted := label_answer(message)) and not urgent:
        text, sc = pasted
        trace["understood"]["intent"] = "nutrition_values"; trace["control"] = dict(action="answer_question", reason="The message lists nutrition values with their targets.")
    if text is None:
        p = s["profile"]; known = all(p[k] for k in ("sex", "age", "height_cm", "weight_kg"))
        d = decide(dict(intent=label, intent_confidence=1, safety=urgent, foods=u["foods"], nutrients=u["nutrients"], unknown_foods=u["unknown_foods"] if label == "log_meal" else [], profile_complete=known or simple))
        trace["control"], a = d, d["action"]
        if a == "give_safety_support":
            text = ("This sounds like it could be an emergency. Please contact your local emergency number or go to the nearest hospital now." if u["emergency"] and not u["safety"] else
                    "I'm sorry you are going through this. It sounds really hard, and you deserve support from a person who can help. Please talk to a doctor, a counsellor or someone you trust today. If you are in danger right now, contact your local emergency number.")
        elif a == "refer_to_professional":
            text = "I cannot diagnose or treat an illness, and no single food cures a disease. Please ask a doctor or a registered dietitian, and do not change prescribed medicine without them. I can explain what a food or nutrient normally does in the body."
        elif label == "log_meal":
            if not u["foods"] and not u["unknown_foods"]:
                text = "Which food did you eat, and how much?"
            else:
                st = dict(items=[entry(e) for e in u["entities"] if e["type"] == "food"], unknown=u["unknown_foods"], meal=u["meal"] or guess_meal(hour), day=day.isoformat())
                text, waiting = advance_meal(db, user, day, st, trace)
        elif a == "request_profile":
            text, extra = "To make a personal plan I need your age, sex, height and weight. Please fill in your profile first.", dict(open="profile")
        elif a == "generate_plan":
            text, extra = plan_answer(db, user, day, s, simple)
        else:
            text, sc, extra = make_answer(label, u, s, user, db, day, simple, trace)
            fuzzy = [e for e in u["entities"] if e["certainty"] < .9 and e["type"] != "body"]
            if fuzzy and label not in ("greeting", "thanks", "help", "other"):
                text = f"I read “{fuzzy[0]['text']}” as {name(fuzzy[0]['id']).lower() if fuzzy[0]['type'] == 'food' else nn(fuzzy[0]['id'])}.\n" + text

    new = {k: v[:3] for k, v in (("foods", u["foods"]), ("nutrients", u["nutrients"]), ("body", u["body"])) if v}
    if sc:
        extra.update(scene=sc, ask=OFFER)
        waiting = dict(waiting="explain", scene=sc)
    if memory.get("small_talk") and label not in ("greeting", "thanks", "help"):
        conv.title = re.sub(r"\s+", " ", message)[:60]  # a chat that began with "hello" is named after its first real question
    conv.state = dict(small_talk=label in ("greeting", "help") and memory.get("small_talk", True), pending=waiting, context=new if new.get("foods") or new.get("nutrients") else {**context, **new})
    conv.updated_at = datetime.now()
    meta = dict(trace=trace, **extra)
    db.add_all([ChatMessage(user_id=user.id, conversation_id=conv.id, role="user", text=message), msg := ChatMessage(user_id=user.id, conversation_id=conv.id, role="assistant", text=text, meta=meta)])
    db.commit()
    return dict(id=msg.id, conversation_id=conv.id, title=conv.title, text=text, **meta)
