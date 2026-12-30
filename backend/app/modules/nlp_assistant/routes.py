from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, delete, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.models import ChatMessage, Conversation, User
from app.core.security import current_user
from .service import respond

router = APIRouter(prefix="/assistant", tags=["NLP assistant"])


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=600)
    conversation_id: int | None = None  # empty starts a new conversation
    day: date | None = None
    hour: int | None = Field(None, ge=0, le=23)  # local hour, used to guess the meal
    simple: bool = False  # question-only screen: there is no profile or planner page to send the user to


class Title(BaseModel):
    title: str = Field(min_length=1, max_length=80)


def own(db, user, cid) -> Conversation:
    c = db.get(Conversation, cid)
    if not c or c.user_id != user.id:
        raise HTTPException(404, "Conversation not found")
    return c


@router.post("/chat")
def chat(body: Message, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = own(db, user, body.conversation_id) if body.conversation_id else None
    return respond(db, user, body.text.strip() or "help", body.day or date.today(), body.hour, body.simple, c)


@router.get("/conversations")
def conversations(user: User = Depends(current_user), db: Session = Depends(get_db)):
    last = select(func.max(ChatMessage.id)).where(ChatMessage.conversation_id == Conversation.id).scalar_subquery()  # MySQL times are whole seconds, so the newest message decides
    rows = db.scalars(select(Conversation).where(Conversation.user_id == user.id).order_by(last.desc(), Conversation.id.desc())).all()
    return [dict(id=c.id, title=c.title, updated_at=c.updated_at.isoformat()) for c in rows]


@router.get("/conversations/{cid}")
def messages(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = own(db, user, cid)
    rows = db.scalars(select(ChatMessage).where(ChatMessage.conversation_id == cid).order_by(ChatMessage.id)).all()
    return dict(id=c.id, title=c.title, messages=[dict(id=m.id, role=m.role, text=m.text, **(m.meta or {})) for m in rows])


@router.patch("/conversations/{cid}")
def rename(cid: int, body: Title, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = own(db, user, cid); c.title = body.title.strip() or c.title
    db.commit()
    return dict(id=c.id, title=c.title)


@router.delete("/conversations/{cid}", status_code=204)
def remove(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    own(db, user, cid)
    db.execute(delete(ChatMessage).where(ChatMessage.conversation_id == cid))
    db.execute(delete(Conversation).where(Conversation.id == cid))
    db.commit()
