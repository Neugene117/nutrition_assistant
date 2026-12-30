from fastapi import APIRouter, Depends, Query

from app.core.security import current_user
from app.modules.expert_system.knowledge_base import amount, foods
from app.modules.nlp_assistant.understanding import find_entities, normalise, suggest

router = APIRouter(prefix="/foods", tags=["Foods"], dependencies=[Depends(current_user)])


def card(f):
    return dict(id=f["id"], name=f["name"], group=f["group"], tags=f["tags"], model=f["model"], color=f["color"], serving_g=f["serving_g"], serving_label=f["serving_label"],
                kcal=round(amount(f, "kcal")), protein=round(amount(f, "protein"), 1), carbs=round(amount(f, "carbs"), 1), fat=round(amount(f, "fat"), 1), meals=f["meals"])


@router.get("")
def list_foods():
    return [card(f) for f in foods().values()]


@router.get("/search")
def search(q: str = Query(min_length=1, max_length=80)):
    """Finds a food by name. Reports how certain the match is, and offers suggestions when unsure."""
    e = [x for x in find_entities(normalise(q)) if x["type"] == "food"]
    ids = list(dict.fromkeys(x["id"] for x in e))
    ids += [f["id"] for f in foods().values() if q.lower() in f["name"].lower() and f["id"] not in ids]
    cert = min((x["certainty"] for x in e), default=1.0 if ids else 0.0)
    return dict(matches=[card(foods()[i]) for i in ids], certainty=cert, status="exact" if ids and cert == 1 else "probable" if ids else "unknown", suggestions=[] if ids and cert == 1 else suggest(q))
