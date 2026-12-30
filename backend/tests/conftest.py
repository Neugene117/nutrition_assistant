"""Tests run against MySQL. Set TEST_DATABASE_URL to use another server."""
import os
import sys
import uuid
from datetime import date
from pathlib import Path

os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL", "mysql+pymysql://root:@127.0.0.1:3306/nutrition_test?charset=utf8mb4")
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-for-hs256"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, engine
from app.main import app


@pytest.fixture(scope="session")
def client():
    Base.metadata.drop_all(engine)
    with TestClient(app) as c:
        yield c


class Api:
    def __init__(self, c, token, email):
        self.c, self.h, self.email, self.chat = c, {"Authorization": f"Bearer {token}"}, email, None

    def __getattr__(self, verb):
        def call(url, **kw):
            r = getattr(self.c, verb)("/api" + url, headers=self.h, **kw)
            return r
        return call

    def say(self, text, new=False, **more):
        """Continues the open conversation, or starts a new one."""
        r = self.post("/assistant/chat", json={"text": text, "day": date.today().isoformat(), "hour": 12, "conversation_id": None if new else self.chat, **more})
        assert r.status_code == 200, r.text
        self.chat = r.json()["conversation_id"]
        return r.json()


@pytest.fixture
def new_user(client):
    def make(**profile):
        email = f"{uuid.uuid4().hex[:10]}@test.org"
        r = client.post("/api/auth/register", json=dict(name="Test User", email=email, password="correct-horse"))
        assert r.status_code == 201, r.text
        api = Api(client, r.json()["token"], email)
        if profile:
            body = {**dict(name="Test User", sex="female", age=22, height_cm=165, weight_kg=60, activity="moderate", goal="balanced", diet="none"), **profile}
            r = api.put("/me/profile", json=body)
            assert r.status_code == 200, r.text
        return api
    return make
