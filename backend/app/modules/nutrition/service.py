"""Nutrition analysis: food facts, daily totals and the user's current situation."""
from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import Meal, MealItem, PantryItem, User
from app.modules.expert_system.knowledge_base import amount, base_facts, foods
from app.modules.expert_system.nutrients import BENEFICIAL, NUTRIENTS, requirements

WARNINGS = {
 "beef_liver": "Very high in preformed vitamin A. Advice in pregnancy is to avoid liver; others should eat it only occasionally.",
 "cassava": "Raw cassava can release cyanide. Always peel it, soak it if it is a bitter variety, and cook it fully. Values here are for raw weight.",
 "kidney_beans": "Dry kidney beans must be boiled hard before eating. Undercooked beans contain a lectin that causes vomiting.",
 "honey": "Never give honey to a baby under 12 months.",
 "tuna": "Tuna contains some mercury. Pregnant people and children should follow local limits.",
 "maize_flour": "Values are for the dry flour, not for cooked ugali.", "oats": "Values are for dry oats.", "sorghum": "Values are for dry grain.",
}
ALLERGEN_TEXT = {"nuts": "nuts or peanuts", "dairy": "milk", "egg": "egg", "fish": "fish", "shellfish": "shellfish", "soy": "soy", "gluten": "gluten (wheat)"}
VIT_K_FOODS = {"spinach", "kale", "amaranth", "broccoli", "lettuce", "cabbage"}


def food_or_404(fid):
    f = foods().get(fid)
    if not f:
        raise HTTPException(404, f"Unknown food: {fid}")
    return f


def analyse_food(fid: str, grams: float | None = None) -> dict:
    f = food_or_404(fid)
    grams = grams or f["serving_g"]
    facts = set(base_facts())
    nutrients = [dict(id=n, name=i["name"], unit=i["unit"], amount=round(amount(f, n, grams), 2), reported=n in f["per100"], kind=i["kind"],
                      dv_percent=round(100 * amount(f, n, grams) / i["dv"]) if i["dv"] else None) for n, i in NUTRIENTS.items()]
    high = [n for n in BENEFICIAL if ("high_in", fid, n) in facts]
    source = [n for n in BENEFICIAL if ("source_of", fid, n) in facts]
    benefits = [dict(nutrient=n, name=NUTRIENTS[n]["name"], level="high" if n in high else "source", body=NUTRIENTS[n]["body"],
                     text=f"{NUTRIENTS[n]['name']} {NUTRIENTS[n]['function']}.", source=NUTRIENTS[n]["source"]) for n in high + source]
    warn = [WARNINGS[fid]] if fid in WARNINGS else []
    warn += [f"High in {NUTRIENTS[n]['name'].lower()}: at least 20% of the daily limit per serving." for n in ("sodium", "sat_fat") if ("high_in_limit", fid, n) in facts]
    if f["group"] == "sweet" and amount(f, "sugars") >= 4:
        warn.append(f"Mostly sugar: {amount(f, 'sugars'):.0f} g per serving.")
    if fid in VIT_K_FOODS:
        warn.append("Rich in vitamin K. People taking warfarin should keep their intake steady and ask their clinician.")
    al = [ALLERGEN_TEXT[t] for t in f["tags"] if t in ALLERGEN_TEXT]
    if al:
        warn.append(f"Allergen: contains {', '.join(al)}.")
    if f["not_reported"]:
        warn.append("USDA reports no value for: " + ", ".join(NUTRIENTS[n]["name"].lower() for n in f["not_reported"]) + ".")
    return dict(id=fid, name=f["name"], group=f["group"], tags=f["tags"], grams=round(grams, 1), serving_g=f["serving_g"], serving_label=f["serving_label"], model=f["model"], color=f["color"],
                needs_cooking=f["needs_cooking"], nutrients=nutrients, benefits=benefits, warnings=warn, source=dict(name="USDA National Nutrient Database SR28", ndb=f["ndb"], description=f["usda_name"]))


def profile_dict(user: User) -> dict:
    p = user.profile
    return dict(sex=p.sex, age=p.age, height_cm=p.height_cm, weight_kg=p.weight_kg, activity=p.activity, goal=p.goal, diet=p.diet,
                avoid_tags=p.avoid_tags or [], disliked_foods=p.disliked_foods or [])


def item_view(i: MealItem) -> dict:
    f = foods()[i.food_id]
    return dict(id=i.id, food_id=i.food_id, name=f["name"], model=f["model"], color=f["color"], grams=i.grams, estimated=i.estimated, certainty=i.certainty,
                **{n: round(amount(f, n, i.grams), 1) for n in ("kcal", "protein", "carbs", "fat")})


def meal_view(m: Meal) -> dict:
    items = [item_view(i) for i in m.items]
    return dict(id=m.id, day=m.day.isoformat(), meal_type=m.meal_type, source=m.source, items=items, kcal=round(sum(i["kcal"] for i in items)))


def day_meals(db: Session, uid: int, day: date) -> list[Meal]:
    order = {"breakfast": 0, "lunch": 1, "dinner": 2, "snack": 3}
    return sorted(db.scalars(select(Meal).where(Meal.user_id == uid, Meal.day == day)).all(), key=lambda m: (order.get(m.meal_type, 9), m.id))


def sum_items(items) -> dict:
    db = foods()
    return {n: round(sum(amount(db[i.food_id], n, i.grams) for i in items), 2) for n in NUTRIENTS}


def day_summary(db: Session, user: User, day: date) -> dict:
    meals, req = day_meals(db, user.id, day), requirements(profile_dict(user))
    items = [i for m in meals for i in m.items]
    t, tg = sum_items(items), req["targets"]
    # amounts the user did not state may be half or one and a half times the assumed serving
    est = [i for i in items if i.estimated]
    et = sum_items(est)
    return dict(day=day.isoformat(), meals=[meal_view(m) for m in meals], totals=t, targets=tg, percent={n: round(100 * t[n] / tg[n]) for n in tg},
                personal=req["personal"], notes=req["notes"], bmi=req["bmi"], estimated_items=len(est),
                kcal_range=[round(t["kcal"] - .5 * et["kcal"]), round(t["kcal"] + .5 * et["kcal"])] if est else None)


def situation(db: Session, user: User, day: date) -> dict:
    """Everything the expert system needs to know about the user right now."""
    p, today = profile_dict(user), day_summary(db, user, day)
    week = db.scalars(select(Meal).where(Meal.user_id == user.id, Meal.day >= day - timedelta(days=6), Meal.day <= day)).all()
    pct, basis = {}, "none"
    if today["meals"]:
        pct, basis = today["percent"], "today so far"
    elif week:
        days = {m.day for m in week}
        t = sum_items([i for m in week for i in m.items])
        pct, basis = {n: round(100 * t[n] / len(days) / v) for n, v in today["targets"].items()}, f"average of {len(days)} recorded day(s) this week"
    pantry = set(db.scalars(select(PantryItem.food_id).where(PantryItem.user_id == user.id)).all())
    return dict(profile=p, targets=today["targets"], percent=pct, basis=basis, pantry=pantry,
                recent={i.food_id for m in week if m.day >= day - timedelta(days=2) for i in m.items}, summary=today)


def user_facts(s: dict) -> list:
    p = s["profile"]
    f = [("goal", "user", p["goal"]), ("diet", "user", p["diet"])]
    f += [("avoids", "user", t) for t in p["avoid_tags"]] + [("dislikes", "user", x) for x in p["disliked_foods"]]
    f += [("intake_pct", "user", n, v) for n, v in s["percent"].items()] + [("available", x) for x in s["pantry"]]
    return f
