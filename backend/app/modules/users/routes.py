from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.models import PantryItem, User
from app.core.security import current_user
from app.modules.expert_system.knowledge_base import foods
from app.modules.expert_system.nutrients import ACTIVITY, ALLERGENS, DIETS, GOALS, requirements
from app.modules.nutrition.service import profile_dict

router = APIRouter(prefix="/me", tags=["Users"])


class ProfileIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    sex: Literal["male", "female"] | None = None
    age: int | None = Field(None, ge=18, le=100)
    height_cm: float | None = Field(None, ge=120, le=230)
    weight_kg: float | None = Field(None, ge=30, le=250)
    activity: Literal["sedentary", "light", "moderate", "active"] = "moderate"
    goal: str = "balanced"
    diet: str = "none"
    avoid_tags: list[str] = []
    disliked_foods: list[str] = []


def view(u):
    p = profile_dict(u)
    return dict(id=u.id, name=u.name, email=u.email, profile=p, requirements=requirements(p),
                options=dict(goals={k: v[0] for k, v in GOALS.items()}, diets=list(DIETS), allergens=ALLERGENS, activity=list(ACTIVITY)))


@router.get("")
def me(user: User = Depends(current_user)):
    return view(user)


@router.put("/profile")
def update_profile(body: ProfileIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.goal not in GOALS or body.diet not in DIETS or set(body.avoid_tags) - set(ALLERGENS) or set(body.disliked_foods) - set(foods()):
        raise HTTPException(422, "Unknown goal, diet, allergen or food")
    d = body.model_dump(); user.name = d.pop("name")
    for k, v in d.items():
        setattr(user.profile, k, v)
    db.commit()
    return view(user)


@router.get("/pantry")
def pantry(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return sorted(db.scalars(select(PantryItem.food_id).where(PantryItem.user_id == user.id)).all())


@router.put("/pantry")
def set_pantry(food_ids: list[str], user: User = Depends(current_user), db: Session = Depends(get_db)):
    if set(food_ids) - set(foods()):
        raise HTTPException(422, "Unknown food")
    db.execute(delete(PantryItem).where(PantryItem.user_id == user.id))
    db.add_all(PantryItem(user_id=user.id, food_id=f) for f in set(food_ids))
    db.commit()
    return sorted(set(food_ids))
