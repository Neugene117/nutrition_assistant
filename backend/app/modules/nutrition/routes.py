from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.security import current_user
from app.modules.expert_system.knowledge_base import foods
from app.modules.expert_system.nutrients import BODY, NUTRIENTS
from app.modules.meal_planning.planner import totals
from .service import analyse_food, food_or_404

router = APIRouter(prefix="/nutrition", tags=["Nutrition analysis"], dependencies=[Depends(current_user)])


class Portion(BaseModel):
    food_id: str
    grams: float = Field(gt=0, le=3000)


@router.get("/foods/{food_id}")
def analyse(food_id: str, grams: float | None = None):
    if grams is not None and not 0 < grams <= 3000:
        grams = None
    return analyse_food(food_id, grams)


@router.post("/analyse")
def analyse_meal(items: list[Portion]):
    for i in items:
        food_or_404(i.food_id)
    t = totals([i.model_dump() for i in items])
    return dict(totals=t, dv_percent={n: round(100 * t[n] / v["dv"]) for n, v in NUTRIENTS.items() if v["dv"]})


@router.get("/nutrients")
def nutrients():
    return list(NUTRIENTS.values())


@router.get("/body")
def body():
    """Educational text for every clickable body part, with example foods ranked by USDA values."""
    from app.modules.expert_system.knowledge_base import amount
    db = foods()
    top = lambda n: [dict(id=f, name=db[f]["name"], model=db[f]["model"], color=db[f]["color"], amount=round(amount(db[f], n), 1)) for f in sorted((f for f in db if db[f]["group"] not in ("sweet", "fast_food")), key=lambda f: -amount(db[f], n))[:4]]
    return {b: dict(id=b, title=t, text=x, nutrients=[dict(id=n, name=NUTRIENTS[n]["name"], unit=NUTRIENTS[n]["unit"], function=NUTRIENTS[n]["function"], kind=NUTRIENTS[n]["kind"], source=NUTRIENTS[n]["source"],
                    foods=top(n) if NUTRIENTS[n]["kind"] != "limit" else []) for n in ns]) for b, (t, x, ns) in BODY.items()}
