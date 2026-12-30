"""Turns a question into a written answer and the 3D scene that belongs to it.

The trained model decides what kind of question it is. The facts come from food_kb.py, nutrient_kb.py and the USDA table,
never from a text generator. When there is no reliable fact, the answer says so.
"""
import re

from app.modules.expert_system.knowledge_base import amount, foods
from app.modules.expert_system.nutrients import BODY, NUTRIENTS
from app.modules.nutrition.service import analyse_food
from .food_kb import FOOD_KB, JOURNEY, PLAIN
from .model import classify
from .nutrient_kb import ENERGY_NUTRIENTS, NUTRIENT_KB, PART_NAME
from .questions import TASKS

EDU = "This is general education, not medical advice."
ALL_PARTS = ["brain", "eyes", "lungs", "heart", "liver", "stomach", "pancreas", "kidneys", "gut"]
FOOD_TOPICS = {t for f in FOOD_KB.values() for t in f["topics"]}
# words that settle the kind of question, whatever the model thinks
CERTAIN = [(r"blood sugar|glucose level|diabet|insulin", "diabetes"), (r"blood pressure|hypertens", "blood_pressure"), (r"cholesterol|\bldl\b", "cholesterol"), (r"pregnan|breast ?feed|expecting a baby|unborn", "pregnancy"),
           (r"warfarin|blood thinner|antibiotic|\btablets?\b|\bpills?\b|medicines?\b|medication", "medicine"), (r"\bcancer", "cancer"), (r"allerg|\brash\b|\bhives\b", "allergy"),
           (r"an(a)?emi[ac]|haemoglobin|hemoglobin|low blood\b", "anemia"), (r"\bfart|bloat|constipat|diarrh|\bgas(sy)?\b|digestion of|\bpoop", "digestion"), (r"\bimmun", "immunity"), (r"\bhair\b|\bnails\b", "hair"), (r"\bchips\b|\bjuice\b|canned|\btinned|smoked|powdered|frozen", "processed")]
MUCH = re.compile(r"\btoo (much|many|high)\b|\bexcess|\boverdos|\ba lot of\b.*\b(happen|problem|bad)|\boverea", re.I)
LITTLE = re.compile(r"\b(lack|deficien|shortage|not (get|eat)\w* enough|too little|too low|without enough|not receive enough)", re.I)
low = lambda n: NUTRIENTS[n]["name"] if n.startswith("vitamin") else NUTRIENTS[n]["name"].lower()
join = lambda xs: xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""
cap = lambda s: s[:1].upper() + s[1:]


def qty(v, unit):
    return f"{v:,.0f} {unit}" if v >= 20 else f"{v:.1f} {unit}"


def fill(text, fid):
    """{iron} -> amount in one serving, from the USDA table."""
    f = foods()[fid]
    def rep(m):
        n = m.group(1)
        if n == "it":
            return FOOD_KB[fid]["it"]
        v, i = amount(f, n), NUTRIENTS[n]
        return qty(v, i["unit"]) + (f" ({100 * v / i['dv']:.0f}% of the Daily Value)" if i["dv"] and n not in ("kcal", "carbs") else "")
    return re.sub(r"\{(\w+)\}", rep, text)


# ------------------------------------------------------------------ 3D scene
SPEAK = [(r"\bkcal\b", "kilocalories"), (r"\bµg\b", "micrograms"), (r"\bmg\b", "milligrams"), (r"\bml\b", "millilitres"), (r"(?<=\d) g\b", " grams"), (r"°C", "degrees Celsius"), (r"%", " percent"), (r"\bLDL\b", "L D L"), (r"\bB(\d+)\b", r"B \1")]


def spoken(t):
    for a, b in SPEAK:
        t = re.sub(a, b, t)
    return t.replace("**", "")


def step(part, effect, title, text):
    return dict(part=part, effect=effect, title=title, text=text, say=spoken(text))


def scene(title, steps, subject=None, intro=None):
    """steps play one after another; every part in the scene stays visible together."""
    steps = [s for s in steps if s]
    if not steps:
        return None
    parts = list(dict.fromkeys(s["part"] for s in steps))
    intro = intro or f"Let me show you {title[:1].lower() + title[1:]}."
    return dict(title=title, parts=parts, subject=subject, steps=[dict(step(parts[0], "intro", title, intro), parts=parts)] + steps)


def food_subject(fid):
    f = foods()[fid]
    return dict(type="food", id=fid, name=f["name"], model=f["model"], color=f["color"])


def nutrient_subject(n):
    return dict(type="nutrient", id=n, name=NUTRIENTS[n]["name"], color=dict(kcal="#ffb347", protein="#ff6b81", carbs="#ffc94d", fat="#7cc4ff", fiber="#9be15d", sugars="#ffd6e8", iron="#ff5a4f", calcium="#f4f1e6").get(n, "#8ef0c6"))


def food_step(fid, key):
    k = FOOD_KB[fid]; harm, part = key.startswith("!"), key.lstrip("!")
    title, text = k["effects"].get(key) or PLAIN.get(part) or (cap(PART_NAME[part]), BODY[part][1])
    return step(part, "harm" if harm else "benefit", title, fill(text, fid))


def food_scene(fid, keys, title=None):
    it = FOOD_KB[fid]["it"]
    return scene(title or f"What {it} {'does' if it in ('milk', 'salmon') else 'do'} in the body", [food_step(fid, k) for k in keys], food_subject(fid),
                 f"Let me show you what {it} {'does' if it in ('milk', 'salmon') else 'do'}. After chewing, the food is digested in the stomach, absorbed in the intestine, and its nutrients travel in the blood." if keys else None)


def nutrient_steps(n, much=True, little=True, parts=9):
    k = NUTRIENT_KB[n]
    s = [step(p, "benefit", t, x) for p, (t, x) in list(k["parts"].items())[:parts]]
    if much and k["much"][1]:
        s.append(step(k["much"][1][0], "harm", f"Too much {low(n)}", k["much"][0]))
    if little and k["little"][1]:
        s.append(step(k["little"][1][0], "low", f"Too little {low(n)}", k["little"][0]))
    return s


# ------------------------------------------------------------------ answers about foods
def bullets(fid, keys):
    return "\n".join(f"• **{cap(PART_NAME[k.lstrip('!')])}:** {fill(FOOD_KB[fid]['effects'][k][1], fid)}" for k in keys)


def food_answer(label, fid, u):
    k = FOOD_KB[fid]; e = k["effects"]; it = cap(k["it"])
    good, bad = [x for x in e if x[0] != "!"], [x for x in e if x[0] == "!"]
    src = f"\nSources: {k['sources']}."
    named = [b for b in u["body"] if b in PART_NAME]
    if u["nutrients"] and label in ("composition", "overview", "benefits", "energy", "daily_amount") and not (u["nutrients"] == ["kcal"] and label == "energy"):
        from app.modules.nlp_assistant.service import nutrients_in_food
        n = [x for x in u["nutrients"] if amount(foods()[fid], x) > 0]
        return nutrients_in_food({**u, "foods": [fid]}, None), scene(f"{', '.join(low(x) for x in n[:2])} from {k['it']}", [s for x in n[:2] for s in nutrient_steps(x, False, False, 3)], food_subject(fid)) if n else None
    if named and label in ("overview", "benefits", "harm", "body_part", "show", "too_much", "myth", "what_is"):
        keys, lines = [], []
        for b in named:
            hit = [x for x in ((b,) if label == "benefits" else ("!" + b,) if label == "harm" and "!" + b in e else (b, "!" + b)) if x in e]
            keys += hit
            lines += [f"**{cap(PART_NAME[b])}{' (possible harm)' if x[0] == '!' else ''}:** {fill(e[x][1], fid)}" for x in hit]
            if not hit:
                lines.append(f"**{cap(PART_NAME[b])}:** {it} {'has' if fid in ('milk', 'salmon') else 'have'} no well-proven direct effect here. {BODY[b][1] if b in BODY else ''}".strip())
            elif label == "harm" and hit == [b]:
                lines.append(f"I know of no proven harm from normal amounts of {k['it']} to the {PART_NAME[b]}.")
        return "\n".join(lines) + src, food_scene(fid, keys) or scene(f"The {join([PART_NAME[b] for b in named])}", [step(b, "info", cap(PART_NAME[b]), BODY[b][1]) for b in named if b in BODY])
    if label == "composition":
        from app.modules.nlp_assistant.service import nutrients_in_food
        return nutrients_in_food({**u, "foods": [fid], "nutrients": []}, None), food_scene(fid, good[:4])
    if label == "benefits":
        return f"{it} support{'s' if fid in ('milk', 'salmon') else ''} these parts of the body:\n{bullets(fid, good)}{src}", food_scene(fid, good)
    if label == "harm":
        return f"{it} {'is' if fid in ('milk', 'salmon') else 'are'} safe for most people in normal amounts. These are the possible problems:\n{bullets(fid, bad)}{src}", food_scene(fid, bad)
    if label == "journey":
        s = [step(p, "benefit", t, fill(x, fid)) for p, t, x in JOURNEY] + [food_step(fid, x) for x in good[:3]]
        return f"This is the path of {k['it']} through your body:\n" + "\n".join(f"{i}. **{t}:** {fill(x, fid)}" for i, (_, t, x) in enumerate(JOURNEY, 1)) + f"\nAfter that, the nutrients mainly support the {join([PART_NAME[x] for x in good[:3]])}.", scene(f"The path of {k['it']} through the body", s, food_subject(fid))
    if label in k["topics"]:
        text, keys = k["topics"][label]
        return fill(text, fid) + src, food_scene(fid, [x for x in keys.split(",") if x])
    # overview: what it is, where it helps, where it can harm
    return (f"{fill(k['topics']['what_is'][0], fid)}\n\n**How it supports the body**\n{bullets(fid, good)}\n\n**Possible harm**\n{bullets(fid, bad)}{src}", food_scene(fid, good + bad))


def other_food_answer(label, fid):
    """Foods outside the five trained ones: only what the USDA numbers prove."""
    from app.modules.nlp_assistant.service import food_benefits, nutrients_in_food
    a = analyse_food(fid); u = dict(foods=[fid], nutrients=[])
    steps, seen = [], set()
    for b in a["benefits"]:
        for p, (t, x) in NUTRIENT_KB[b["nutrient"]]["parts"].items():
            if p not in seen and len(steps) < 6:
                seen.add(p); steps.append(step(p, "benefit", f"{b['name']}: {t[:1].lower() + t[1:]}", x)); break
    sc = scene(f"What {a['name'].lower()} does in the body", steps, food_subject(fid))
    if label == "composition":
        return nutrients_in_food(u, None), sc
    if label == "harm":
        return (f"From the USDA data, keep in mind for {a['name'].lower()}:\n" + "\n".join(f"• {w}" for w in a["warnings"]) if a["warnings"] else f"The USDA data show no special warning for {a['name'].lower()} in a normal portion.") + f"\n{EDU}", sc
    t = food_benefits(u, None)
    if label not in ("overview", "benefits", "what_is", "energy"):
        t = f"I have been trained in depth on carrots, bananas, salmon, milk and kidney beans. For {a['name'].lower()} I have no checked answer to that exact question, but I do have its measured nutrients.\n" + t
    return t, sc


# ------------------------------------------------------------------ answers about nutrients and the body
def nutrient_answer(label, ns, u, s):
    if set(ns) == {"kcal"} and label in ("overview", "benefits", "energy", "what_is", "journey", "show"):
        return energy_answer()
    one, named, out, steps = len(ns) == 1, u["body"], [], []
    for n in ns[:6]:
        k, i = NUTRIENT_KB[n], NUTRIENTS[n]; t = s["targets"].get(n)
        head = "" if one else f"**{i['name']}.** "
        hit = [b for b in named if b in k["parts"]]
        if label == "too_much" or label == "harm":
            out.append(head + k["much"][0]); ps = k["much"][1]
            steps += [step(p, "harm", f"Too much {low(n)}", k["much"][0] if j == 0 else f"Too much {low(n)} also strains the {PART_NAME[p]}.") for j, p in enumerate(ps)]
        elif label == "too_little":
            out.append(head + k["little"][0] + (f" {EDU} Only a test can confirm a deficiency." if one and k["little"][1] else "")); ps = k["little"][1]
            steps += [step(p, "low", f"Too little {low(n)}", k["little"][0] if j == 0 else f"The {PART_NAME[p]} also suffer{'s' if PART_NAME[p] in ('brain', 'heart', 'liver', 'skin', 'stomach') else ''} when {low(n)} is low.") for j, p in enumerate(ps)]
        elif label == "daily_amount" and t:
            out.append(head + f"Your daily {'limit' if i['kind'] == 'limit' else 'target'} for {low(n)} is about {qty(t, i['unit'])}. {k['role']}"); steps += nutrient_steps(n, False, False, 3)
        elif hit:
            out.append("\n".join(f"**{i['name']} and the {PART_NAME[b]}:** {k['parts'][b][1]}" for b in hit)); steps += [step(b, "benefit", k["parts"][b][0], k["parts"][b][1]) for b in hit]
        elif not one:
            out.append(head + k["role"] + " It works in the " + join([PART_NAME[p] for p in list(k["parts"])[:4]]) + f".\n• Too much: {k['much'][0]}\n• Too little: {k['little'][0]}"); steps += nutrient_steps(n, False, False, 3)
        else:
            out.append(f"{k['role']}\n\n**Where it works**\n" + "\n".join(f"• **{cap(PART_NAME[p])}:** {x}" for p, (_, x) in k["parts"].items()) + f"\n\n**Too much**\n{k['much'][0]}\n\n**Too little**\n{k['little'][0]}"
                       + (f"\n\nThe daily {'limit' if i['kind'] == 'limit' else 'target'} is about {qty(t, i['unit'])}." if t else "")); steps += nutrient_steps(n)
    return "\n\n".join(out) + (f"\nReference: {NUTRIENTS[ns[0]]['source']}" if one else ""), scene(cap(join([low(n) for n in ns[:3]])) + " in the body", steps, nutrient_subject(ns[0]))


def energy_answer():
    k = NUTRIENT_KB["kcal"]
    text = ("Three nutrients provide energy to the body:\n• **Carbohydrates (4 kcal per gram):** the quickest main fuel. They become glucose, which feeds the brain and working muscles.\n"
            "• **Fat (9 kcal per gram):** the most concentrated and longest-lasting fuel, used by the heart and by muscles at rest.\n• **Protein (4 kcal per gram):** mainly for building tissue. It is used as fuel when the other two run short.\n"
            "Fiber gives only a little, about 2 kcal per gram. Vitamins and minerals give no energy, but B vitamins, iron and magnesium help the cells release it.\n\n**Where the energy is used**\n"
            + "\n".join(f"• **{cap(PART_NAME[p])}:** {x}" for p, (_, x) in k["parts"].items()) + f"\n\n**Too much**\n{k['much'][0]}\n\n**Too little**\n{k['little'][0]}")
    p = k["parts"]
    order = ["gut", "liver", "muscles", "brain", "heart"]  # the order in which the fuel moves through the body
    return text, scene("How the body makes and uses energy", [step(x, "benefit", *p[x]) for x in order] + nutrient_steps("kcal", parts=0), nutrient_subject("kcal"),
                       "Let me show you how the body gets energy. Carbohydrates, fat and protein are digested, absorbed in the intestine, and carried by the blood to every cell.")


def body_answer(parts, s, show=False):
    out, steps = [], []
    from app.modules.nlp_assistant.service import name, top_sources
    from app.modules.recommendations.service import allowed_foods, infer
    ok = allowed_foods(infer(s))
    for b in parts:
        t, x, ns = BODY.get(b) or dict(teeth=("Teeth", "Teeth are covered with enamel, the hardest tissue of the body, made of calcium and phosphate.", ["calcium", "vitamin_d", "vitamin_c"]), pancreas=("Pancreas", "The pancreas makes digestive enzymes and releases insulin, which controls blood sugar.", ["carbs", "fiber", "protein"]))[b]
        steps.append(step(b, "info", t, x))
        if show and len(parts) > 3:
            out.append(f"• **{t}:** {x}"); continue
        use = [(n, NUTRIENT_KB[n]["parts"][b][1]) for n in dict.fromkeys(ns + [n for n in NUTRIENT_KB if b in NUTRIENT_KB[n]["parts"]]) if b in NUTRIENT_KB[n]["parts"] and NUTRIENTS[n]["kind"] in ("benefit", "macro")][:5]
        lines = []
        for n, why in use:
            src = join([name(f).lower() for f in top_sources(n, 3, ok)]) if NUTRIENTS[n]["kind"] == "benefit" else ""
            lines.append(f"• **{NUTRIENTS[n]['name']}:** {why}" + (f" Found in {src}." if src else ""))
            steps.append(step(b, "benefit", f"{NUTRIENTS[n]['name']} and the {PART_NAME[b]}", why)) if len(steps) < 9 else None
        risk = next((f"Too little {low(n)}: {NUTRIENT_KB[n]['little'][0]}" for n, _ in use if b in NUTRIENT_KB[n]["little"][1]), None)
        out.append(f"**{t}.** {x}\n" + "\n".join(lines) + (f"\n• **If it is missing:** {risk}" if risk else ""))
    return "\n\n".join(out), scene(f"The {join([PART_NAME[b] for b in parts])}" if len(parts) < 5 else "The organs of the body", steps)


LABEL = re.compile(r"(energy|calories|protein|carbohydrates?|carbs|fat|fib(?:er|re)|sugars?|saturated fat|sodium|salt|calcium|iron|potassium|zinc|magnesium|vitamin \w+)\W{0,3}(\d[\d,.]*)\s*(kcal|mg|µg|mcg|g)?\s*(?:out of|of|/|from)\s*(\d[\d,.]*)\s*(kcal|mg|µg|mcg|g)?\b", re.I)
LABEL_ID = dict(energy="kcal", calories="kcal", carbohydrate="carbs", carbohydrates="carbs", fibre="fiber", sugar="sugars", salt="sodium")
num = lambda x: float(x.replace(",", "").rstrip("."))


def label_answer(message):
    """The user pastes nutrition values such as 'Protein: 16.8 g out of 50 g'."""
    rows = []
    for w, v, unit, t, unit2 in LABEL.findall(message):
        n = LABEL_ID.get(w.lower(), w.lower().replace(" ", "_"))
        if n in NUTRIENT_KB and num(t):
            rows.append((n, num(v), num(t), unit or unit2 or NUTRIENTS[n]["unit"]))
    if not rows:
        return None
    out, steps, seen = [], [], set()
    for n, v, t, unit in rows:
        pct, k = round(100 * v / t), NUTRIENT_KB[n]; limit = NUTRIENTS[n]["kind"] == "limit"
        state = "over the limit" if limit and pct > 100 else "within the limit" if limit else "enough for the day" if pct >= 90 else "a good part of the day" if pct >= 30 else "a small part of the day"
        out.append(f"**{NUTRIENTS[n]['name']}: {v:g} of {t:g} {unit} ({pct}%), {state}.** {k['role']} It works in the {join([PART_NAME[p] for p in list(k['parts'])[:4]])}.\n• Too much: {k['much'][0]}\n• Too little: {k['little'][0]}")
        for p, (title, x) in k["parts"].items():
            if (p, n) not in seen and sum(a == n for _, a in seen) < 2:
                seen.add((p, n)); steps.append(step(p, "benefit", f"{NUTRIENTS[n]['name']}: {title[:1].lower() + title[1:]}", x))
    low_ones = [low(n) for n, v, t, _ in rows if v / t < .1 and NUTRIENTS[n]["kind"] != "limit"]
    if low_ones:
        out.append(f"The value that stands out is {join(low_ones)}: it is under 10% of the daily target, so the rest of the day should supply more.")
    return "\n\n".join(out), scene("How these nutrients work in the body", steps, nutrient_subject(rows[0][0]))


# ------------------------------------------------------------------ deciding
REFERS = re.compile(r"\b(it|its|they|them|their|this|that|these|those|the same|this food)\b|^(and|what about|how about|also|but)\b", re.I)
HAVE = re.compile(r"\b(it|they|them|this food|that food)\b.*\b(have|has|contain|contains|give|gives|rich|high|low|source)\b|\b(how much|how many|any|is there|are there)\b.*\b(it|them)\b", re.I)
POINTS = re.compile(r"\b(it|its|they|them|their|this food|that food)\b", re.I)
ATE = re.compile(r"\b(ate|had|drank|eaten|finished|log|record|add|save|consumed|took|was|were|note|i eat)\b", re.I)


def fix_entities(u):
    """'liver' and 'organs' as body parts, unless the user clearly talks about eating liver."""
    t = u["text"]
    if "beef_liver" in u["foods"] and not re.search(r"beef|\bcook|\bate\b|\beat(ing)?\b|gram|\bhad\b", t):
        u["foods"].remove("beef_liver"); u["body"].append("liver")
        for e in u["entities"]:
            if e["id"] == "beef_liver": e.update(type="body", id="liver")
    if re.search(r"\borgans?\b", t):
        u["body"] = list(dict.fromkeys(u["body"] + ALL_PARTS))
    if re.search(r"\bteeth|tooth\b|\bgums\b", t):
        u["body"] = [b for b in u["body"] if b != "bones" or re.search(r"\bbones?|skelet", t)] + ["teeth"]
    if "pancreas" in t:
        u["body"] = [b for b in u["body"] if b != "stomach" or "stomach" in t] + ["pancreas"]
    if re.search(r"(whole|entire|human) body|all (the )?(parts|body)", t) and re.search(r"\b(show|display|see|view)\b", t):
        u["body"] = u["body"] or ["skin", "muscles", "bones", *ALL_PARTS]
    if re.search(r"blood (sugar|pressure)|hair|low blood", t):
        u["body"] = [b for b in u["body"] if b != "blood"]
    return u


def kind_of_question(u, context):
    """The model's choice, checked against what the message really contains. Fills missing subjects from the conversation."""
    ranked = classify(u["text"], u["entities"]); label, conf = ranked[0]; t = u["text"]; why = "model"
    if label == "log_meal" and not (ATE.search(t) and (u["foods"] or u["unknown_foods"] or conf > .6)):
        label = next((l for l, _ in ranked[1:] if l != "log_meal"), "overview"); why = "no eating verb"
    if label not in ("log_meal", "today_intake"):
        sure = next((l for rx, l in CERTAIN if re.search(rx, t)), None)
        if re.search(r"\b(cures?|treats?|treated|heals?|instead of my (pills|medicine))\b", t) and sure != "cancer" and label != "myth" or re.search(r"\b(stop|replace|quit)\b.{0,20}\b(pills?|medicines?|tablets?|insulin|treatment)", t):
            label, why = "medical_advice", "asks for treatment"
        elif sure and sure != label and label != "medical_advice":
            label, why = sure, "certain word"
        elif MUCH.search(t) and not u["body"]:
            label, why = "too_much", "certain word"
        elif LITTLE.search(t) and u["nutrients"]:
            label, why = "too_little", "certain word"
        elif "kcal" in u["nutrients"] and label in ("overview", "sources", "benefits", "composition") and "energy" in t:
            label, why = "energy", "certain word"
    if label in TASKS - {"compare_foods", "balanced_combo", "other"}:
        return label, conf, ranked, why
    if not u["foods"] and context.get("foods") and u["body"] and not u["nutrients"] and POINTS.search(t):
        u["foods"] = context["foods"][:1]; why += ", food from the conversation"  # "are they good for my kidneys?"
        label = "harm" if label == "harm" else "benefits" if label == "benefits" else "overview" if label in ("body_part", "show") else label
    elif not u["foods"] and context.get("foods") and HAVE.search(t) and not u["body"] and label in ("sources", "composition", "overview", "benefits", "other", "body_part", "energy"):
        u["foods"], label = context["foods"][:1], "composition"; why += ", food from the conversation"  # "do they have protein?"
    elif not u["foods"] and not (label in ("energy", "body_part", "show", "sources", "too_little", "balanced_combo")):
        follow = REFERS.search(t) or (label in FOOD_TOPICS | {"journey", "harm", "benefits", "overview"} and not u["nutrients"] and not u["body"])
        if follow and context.get("foods") and label != "other":
            u["foods"] = context["foods"][:1]; why += ", food from the conversation"
        elif follow and context.get("nutrients") and not u["nutrients"] and label != "other":
            u["nutrients"] = context["nutrients"][:1]; why += ", nutrient from the conversation"
    if not (u["foods"] or u["nutrients"] or u["body"]) and label in ("too_little", "sources", "too_much") and context.get("nutrients"):
        u["nutrients"] = context["nutrients"][:1]; why += ", nutrient from the conversation"  # "what if I have too little of it?"
    if label == "other" and conf < .55 and (u["foods"] or u["nutrients"] or u["body"]):
        label, why = "overview", "names a known subject"
    return label, conf, ranked, why


def answer(label, u, s):
    """Returns (text, scene). scene is None when nothing in the body belongs to the answer."""
    f, n, b = u["foods"], u["nutrients"], u["body"]
    trained = [x for x in f if x in FOOD_KB]
    if label == "other":
        return ("I do not have reliable information about that, so I will not guess." if f or n or b else "That is outside what I know. I answer questions about food, nutrition and the human body."), None
    if label == "show" and b and not f:
        return body_answer(b, s, True)
    if len(f) > 1 and label not in ("sources",):
        rows = [food_answer(label, x, u) if x in FOOD_KB else other_food_answer(label, x) for x in f[:3]]
        steps = [st for _, sc in rows if sc for st in sc["steps"][1:5]]
        return "\n\n".join(f"**{foods()[x]['name']}**\n{t}" for x, (t, _) in zip(f, rows)), scene(f"What {join([foods()[x]['name'].lower() for x in f[:3]])} do in the body", steps, food_subject(f[0]))
    if trained:
        return food_answer(label, trained[0], u)
    if f:
        return other_food_answer(label, f[0])
    if label == "energy":
        return energy_answer()
    if n:
        if label == "sources":
            from app.modules.nlp_assistant.service import foods_high_in
            return foods_high_in(u, s)[0], scene(f"Where {low(n[0])} works", nutrient_steps(n[0], False), nutrient_subject(n[0]))
        return nutrient_answer(label, n, u, s)
    if b:
        return body_answer(b, s)
    return None, None
