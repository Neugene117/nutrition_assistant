"""Meal tracking (confirmed meals only) with daily and weekly summaries."""
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.models import Meal, MealItem, PlanMeal, User
from app.core.security import current_user
from app.modules.expert_system.nutrients import requirements
from app.modules.nutrition.service import day_summary, food_or_404, meal_view, profile_dict, sum_items

router = APIRouter(prefix="/reports", tags=["Meal tracking and reports"])
MealType = Literal["breakfast", "lunch", "dinner", "snack"]


class Item(BaseModel):
    food_id: str
    grams: float | None = Field(None, gt=0, le=3000)  # None = the user does not know the amount


class MealIn(BaseModel):
    day: date
    meal_type: MealType
    items: list[Item] = Field(min_length=1, max_length=30)


@router.post("/meals", status_code=201)
def add_meal(body: MealIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.day > date.today() + timedelta(days=1):
        raise HTTPException(422, "You can only record meals you have already eaten")
    items = []
    for i in body.items:
        f = food_or_404(i.food_id)
        items.append(MealItem(food_id=i.food_id, grams=i.grams or f["serving_g"], estimated=i.grams is None, certainty=1.0 if i.grams else .5))
    m = Meal(user_id=user.id, day=body.day, meal_type=body.meal_type, source="manual", items=items)
    db.add(m); db.commit()
    return meal_view(m)


@router.delete("/meals/{meal_id}", status_code=204)
def delete_meal(meal_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    m = db.get(Meal, meal_id)
    if not m or m.user_id != user.id:
        raise HTTPException(404, "Meal not found")
    for pm in db.scalars(select(PlanMeal).where(PlanMeal.meal_id == m.id)).all():
        pm.status, pm.meal_id = "planned", None
    db.delete(m); db.commit()


@router.get("/daily")
def daily(day: date | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return day_summary(db, user, day or date.today())


@router.get("/weekly")
def weekly(end: date | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    end = end or date.today()
    start = end - timedelta(days=6)
    meals = db.scalars(select(Meal).where(Meal.user_id == user.id, Meal.day >= start, Meal.day <= end)).all()
    tg = requirements(profile_dict(user))["targets"]
    days = []
    for k in range(7):
        d = start + timedelta(days=k)
        ms = [m for m in meals if m.day == d]
        days.append(dict(day=d.isoformat(), meals=len(ms), totals=sum_items([i for m in ms for i in m.items])))
    rec = [d for d in days if d["meals"]]
    avg = {n: round(sum(d["totals"][n] for d in rec) / len(rec), 1) for n in tg} if rec else {}
    return dict(start=start.isoformat(), end=end.isoformat(), days=days, recorded_days=len(rec), average=avg, targets=tg, percent={n: round(100 * v / tg[n]) for n, v in avg.items()})
