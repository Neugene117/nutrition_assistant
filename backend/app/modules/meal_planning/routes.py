from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.models import Plan, User
from app.core.security import current_user
from app.modules.expert_system.knowledge_base import foods
from app.modules.nutrition.service import situation
from .service import confirm_meal, create_plan, get_plan, get_plan_meal, plan_view, replan

router = APIRouter(prefix="/plans", tags=["Meal planning"])


class PlanIn(BaseModel):
    day: date
    use_pantry: bool = False
    snack: bool = True


class Eaten(BaseModel):
    food_id: str
    grams: float = Field(gt=0, le=3000)


def show(db, user, p):
    s = situation(db, user, p.day)
    return plan_view(p, s["targets"], s["pantry"] if p.trace.get("used_pantry") else None)


@router.post("", status_code=201)
def create(body: PlanIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return show(db, user, create_plan(db, user, body.day, body.use_pantry, body.snack))


@router.get("")
def current(day: date, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.scalars(select(Plan).where(Plan.user_id == user.id, Plan.day == day).order_by(Plan.id.desc())).first()
    return show(db, user, p) if p else None


@router.post("/{pid}/meals/{meal}/confirm")
def confirm(pid: int, meal: str, eaten: list[Eaten] | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if eaten and {e.food_id for e in eaten} - set(foods()):
        raise HTTPException(422, "Unknown food")
    confirm_meal(db, user, pid, meal, [e.model_dump() for e in eaten] if eaten else None)
    return show(db, user, get_plan(db, user, pid))


@router.post("/{pid}/meals/{meal}/skip")
def skip(pid: int, meal: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = get_plan(db, user, pid); m = get_plan_meal(p, meal)
    if m.status == "eaten":
        raise HTTPException(409, "This meal is already recorded as eaten")
    m.status = "planned" if m.status == "skipped" else "skipped"
    db.commit()
    return show(db, user, p)


@router.post("/{pid}/meals/{meal}/replan")
def change(pid: int, meal: str, unavailable: list[str], user: User = Depends(current_user), db: Session = Depends(get_db)):
    return show(db, user, replan(db, user, pid, meal, unavailable))
