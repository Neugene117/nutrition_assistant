from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.models import User
from app.core.security import current_user
from app.modules.expert_system.nutrients import BENEFICIAL
from app.modules.nutrition.service import situation
from .service import recommend

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("")
def get(day: date | None = None, nutrient: str | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if nutrient and nutrient not in BENEFICIAL:
        raise HTTPException(422, "Unknown nutrient")
    return recommend(situation(db, user, day or date.today()), nutrient=nutrient)
