"""3D AI Intelligent Nutrition Assistant - API entry point. Also serves the built frontend when it exists."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text

from app.core import models
from app.core.config import CORS_ORIGINS, FRONTEND_DIST
from app.core.database import Base, SessionLocal, engine
from app.modules.ai_lab.routes import router as lab
from app.modules.auth.routes import router as auth
from app.modules.expert_system.knowledge_base import foods
from app.modules.expert_system.nutrients import NUTRIENTS
from app.modules.foods.routes import router as food_routes
from app.modules.image_recognition.routes import router as images
from app.modules.meal_planning.routes import router as plans
from app.modules.nlp_assistant.routes import router as assistant
from app.modules.nlp_assistant.understanding import model
from app.modules.qa_model.model import classify
from app.modules.nutrition.routes import router as nutrition
from app.modules.recommendations.routes import router as recommendations
from app.modules.reports.routes import router as reports
from app.modules.robotics.routes import router as robot
from app.modules.users.routes import router as users


def seed():
    """Copies the USDA food table into the database the first time, and refreshes changed rows."""
    with SessionLocal() as db:
        for n in NUTRIENTS.values():
            db.merge(models.Nutrient(id=n["id"], name=n["name"], unit=n["unit"], daily_value=n["dv"]))
        db.flush()
        if db.query(models.FoodNutrient).count() != sum(len(f["per100"]) for f in foods().values()):
            for f in foods().values():
                db.merge(models.Food(id=f["id"], usda_ndb=f["ndb"], name=f["name"], usda_name=f["usda_name"], food_group=f["group"], serving_g=f["serving_g"], serving_label=f["serving_label"],
                                     nutrients=[models.FoodNutrient(food_id=f["id"], nutrient_id=n, amount_per_100g=v) for n, v in f["per100"].items()]))
        db.commit()


def upgrade():
    """Databases made before saved conversations existed: adds the column and puts each user's old messages in one conversation."""
    if "conversation_id" in {c["name"] for c in inspect(engine).get_columns("chat_messages")}:
        return
    with engine.begin() as c:
        c.execute(text("ALTER TABLE chat_messages ADD COLUMN conversation_id INTEGER NULL" + (" , ADD INDEX ix_chat_messages_conversation_id (conversation_id), ADD FOREIGN KEY (conversation_id) REFERENCES conversations (id) ON DELETE CASCADE" if engine.dialect.name == "mysql" else "")))
        for (uid,) in c.execute(text("SELECT DISTINCT user_id FROM chat_messages")).all():
            first = c.execute(text("SELECT text FROM chat_messages WHERE user_id = :u ORDER BY id LIMIT 1"), dict(u=uid)).scalar()
            cid = c.execute(models.Conversation.__table__.insert().values(user_id=uid, title=first[:60], state={})).inserted_primary_key[0]
            c.execute(text("UPDATE chat_messages SET conversation_id = :c WHERE user_id = :u"), dict(c=cid, u=uid))


@asynccontextmanager
async def lifespan(_):
    Base.metadata.create_all(engine)
    upgrade()
    seed()
    model()  # prepare both language models now so the first chat message is fast
    classify("hello", [])
    yield


app = FastAPI(title="3D AI Intelligent Nutrition Assistant", version="1.0.0", lifespan=lifespan, docs_url="/api/docs", openapi_url="/api/openapi.json")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(GZipMiddleware, minimum_size=1024)
for r in (auth, users, food_routes, nutrition, recommendations, plans, reports, assistant, images, robot, lab):
    app.include_router(r, prefix="/api")


@app.get("/api/health", tags=["System"])
def health():
    with engine.connect() as c:
        c.execute(text("SELECT 1"))
    return dict(status="ok", database=engine.dialect.name, foods=len(foods()))


if (FRONTEND_DIST / "index.html").exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")
    app.mount("/models", StaticFiles(directory=FRONTEND_DIST / "models"), name="models")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "Not found")
        f = (FRONTEND_DIST / path).resolve()
        return FileResponse(f if path and f.is_file() and f.is_relative_to(FRONTEND_DIST.resolve()) else FRONTEND_DIST / "index.html")
