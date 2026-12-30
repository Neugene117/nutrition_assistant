"""3D AI Intelligent Nutrition Assistant - API entry point. Also serves the built frontend when it exists."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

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


@asynccontextmanager
async def lifespan(_):
    Base.metadata.create_all(engine)
    seed()
    model()  # train the intent classifier now (under a second) so the first chat message is fast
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
