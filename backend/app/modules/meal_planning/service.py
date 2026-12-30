"""PLANNING AND ACTING - stores plans, records confirmed meals, and replans when the real kitchen differs from the plan."""
from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import Meal, MealItem, Plan, PlanMeal, User
from app.modules.expert_system.knowledge_base import amount, foods
from app.modules.nutrition.service import situation
from app.modules.recommendations.service import allowed_foods, infer
from .planner import action_plan, evaluate, make_plan


def create_plan(db: Session, user: User, day: date, use_pantry=False, snack=True) -> Plan:
    s = situation(db, user, day)
    pantry = s["pantry"] if use_pantry else None
    if use_pantry and len(pantry) < 3:
        raise HTTPException(422, "Add at least 3 foods to your kitchen list first")
    # vary the menu: foods in the last plans and meals get a small penalty
    last = db.scalars(select(Plan).where(Plan.user_id == user.id, Plan.day >= day - timedelta(days=2)).order_by(Plan.id.desc()).limit(3)).all()
    recent = s["recent"] | {i["food_id"] for p in last for m in p.meals for i in m.items}
    r = make_plan(s["targets"], s["profile"]["goal"], allowed_foods(infer(s)), pantry, snack, recent)
    if not r["meals"]:
        raise HTTPException(422, "No meal could be planned with these foods and settings")
    for old in db.scalars(select(Plan).where(Plan.user_id == user.id, Plan.day == day)).all():
        if all(m.status == "planned" for m in old.meals):
            db.delete(old)  # an untouched plan for the same day is replaced
    p = Plan(user_id=user.id, day=day, goal=s["profile"]["goal"], trace=dict(search=r["search"], notes=r["notes"], used_pantry=use_pantry, replans=[]),
             meals=[PlanMeal(meal_type=m, items=i) for m, i in r["meals"].items()])
    db.add(p); db.commit()
    return p


def get_plan(db, user, pid) -> Plan:
    p = db.get(Plan, pid)
    if not p or p.user_id != user.id:
        raise HTTPException(404, "Plan not found")
    return p


def get_plan_meal(plan, meal) -> PlanMeal:
    m = next((m for m in plan.meals if m.meal_type == meal), None)
    if not m:
        raise HTTPException(404, "This meal is not in the plan")
    return m


def plan_view(p: Plan, targets, pantry=None) -> dict:
    db = foods()
    items = lambda m: [dict(**i, name=db[i["food_id"]]["name"], model=db[i["food_id"]]["model"], color=db[i["food_id"]]["color"], group=db[i["food_id"]]["group"],
                            **{n: round(amount(db[i["food_id"]], n, i["grams"]), 1) for n in ("kcal", "protein", "carbs", "fat")}) for i in m.items]
    meals = [dict(id=m.id, meal_type=m.meal_type, status=m.status, items=items(m), kcal=round(sum(i["kcal"] for i in items(m)))) for m in p.meals]
    return dict(id=p.id, day=p.day.isoformat(), goal=p.goal, meals=meals, targets=targets, evaluation=evaluate([i for m in p.meals for i in m.items], targets),
                actions=action_plan({m.meal_type: m.items for m in p.meals}, pantry), trace=p.trace)


def confirm_meal(db, user, pid, meal, eaten=None) -> PlanMeal:
    """Only this step turns a planned meal into an eaten one."""
    m = get_plan_meal(p := get_plan(db, user, pid), meal)
    if m.status == "eaten":
        raise HTTPException(409, "This meal is already recorded as eaten")
    items = eaten if eaten else m.items
    rec = Meal(user_id=user.id, day=p.day, meal_type=meal, source="plan", items=[MealItem(food_id=i["food_id"], grams=i["grams"]) for i in items])
    db.add(rec); db.flush()
    m.status, m.meal_id = "eaten", rec.id
    db.commit()
    return m


def replan(db, user, pid, meal, unavailable: list[str]) -> Plan:
    """Execution monitoring: a planned food is missing, so only the affected meal is planned again."""
    p = get_plan(db, user, pid)
    m = get_plan_meal(p, meal)
    if m.status != "planned":
        raise HTTPException(409, "Only planned meals can be changed")
    s = situation(db, user, p.day)
    old = [i["food_id"] for i in m.items]
    allowed = [f for f in allowed_foods(infer(s)) if f not in unavailable]
    keep = {x.meal_type: x.items for x in p.meals if x.meal_type != meal}
    r = make_plan(s["targets"], p.goal, allowed, s["pantry"] - set(unavailable) if p.trace.get("used_pantry") else None, "snack" in {x.meal_type for x in p.meals}, set(), only={meal}, keep=keep)
    if meal not in r["meals"]:
        raise HTTPException(422, "No replacement is possible with the remaining foods")
    m.items = r["meals"][meal]
    new = [i["food_id"] for i in m.items]
    p.trace = {**p.trace, "replans": p.trace.get("replans", []) + [dict(meal=meal, missing=unavailable, before=old, after=new)]}
    db.commit()
    return p
