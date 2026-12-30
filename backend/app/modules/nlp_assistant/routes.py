from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.models import ChatMessage, DialogState, User
from app.core.security import current_user
from .service import respond

router = APIRouter(prefix="/assistant", tags=["NLP assistant"])


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=600)
    day: date | None = None
    hour: int | None = Field(None, ge=0, le=23)  # local hour, used to guess the meal
    simple: bool = False  # question-only screen: there is no profile or planner page to send the user to


@router.post("/chat")
def chat(body: Message, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return respond(db, user, body.text.strip() or "help", body.day or date.today(), body.hour, body.simple)


@router.get("/history")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(ChatMessage).where(ChatMessage.user_id == user.id).order_by(ChatMessage.id.desc()).limit(60)).all()
    return [dict(id=m.id, role=m.role, text=m.text, **(m.meta or {})) for m in reversed(rows)]


@router.delete("/history", status_code=204)
def clear(user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.execute(delete(ChatMessage).where(ChatMessage.user_id == user.id))
    db.execute(delete(DialogState).where(DialogState.user_id == user.id))
    db.commit()
