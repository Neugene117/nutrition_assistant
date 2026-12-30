from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.security import current_user
from app.modules.nutrition.service import food_or_404
from .simulation import layout, simulate

router = APIRouter(prefix="/robot", tags=["Robotics simulation"], dependencies=[Depends(current_user)])


class Mission(BaseModel):
    food_ids: list[str] = Field(min_length=1, max_length=10)
    obstacles: list[tuple[int, int]] = Field([], max_length=60)


@router.get("/layout")
def get_layout():
    return layout()


@router.post("/run")
def run(m: Mission):
    for f in m.food_ids:
        food_or_404(f)
    return simulate(m.food_ids, m.obstacles)
