"""End-to-end API tests on a real database."""
import io
from datetime import date, timedelta

import pytest
from PIL import Image

DAY = date.today().isoformat()


def test_database_is_connected(client):
    r = client.get("/api/health").json()
    assert r["status"] == "ok" and r["foods"] == 83


def test_food_table_was_copied_exactly(client):
    from app.core.database import SessionLocal
    from app.core.models import FoodNutrient
    from app.modules.expert_system.knowledge_base import foods
    with SessionLocal() as db:
        rows = {(r.food_id, r.nutrient_id): r.amount_per_100g for r in db.query(FoodNutrient)}
    assert rows == {(f, n): v for f, d in foods().items() for n, v in d["per100"].items()}


def test_auth_flow(client, new_user):
    u = new_user()
    assert client.get("/api/me").status_code == 401 and u.get("/me").status_code == 200
    assert client.post("/api/auth/register", json=dict(name="X", email=u.email, password="another-pass")).status_code == 409
    assert client.post("/api/auth/login", json=dict(email=u.email.upper(), password="correct-horse")).status_code == 200
    assert client.post("/api/auth/login", json=dict(email=u.email, password="wrong-pass")).status_code == 401
    assert client.post("/api/auth/register", json=dict(name="X", email="new@test.org", password="short")).status_code == 422
    assert u.post("/auth/logout").status_code == 204 and u.get("/me").status_code == 401


def test_password_is_hashed_and_login_is_limited(client, new_user):
    from app.core.database import SessionLocal
    from app.core.models import User
    u = new_user()
    with SessionLocal() as db:
        h = db.query(User).filter_by(email=u.email).one().password_hash
    assert h.startswith("scrypt$") and "correct-horse" not in h
    codes = [client.post("/api/auth/login", json=dict(email=u.email, password="bad-password")).status_code for _ in range(8)]
    assert codes[:6] == [401] * 6 and codes[-1] == 429


def test_users_cannot_touch_each_others_data(new_user):
    a, b = new_user(goal="balanced"), new_user(goal="balanced")
    m = a.post("/reports/meals", json=dict(day=DAY, meal_type="lunch", items=[dict(food_id="egg", grams=100)])).json()
    p = a.post("/plans", json=dict(day=DAY)).json()
    assert b.delete(f"/reports/meals/{m['id']}").status_code == 404
    assert b.post(f"/plans/{p['id']}/meals/lunch/confirm").status_code == 404
    assert b.get("/reports/daily").json()["meals"] == []


def test_tracking_totals(new_user):
    u = new_user(goal="balanced")
    u.post("/reports/meals", json=dict(day=DAY, meal_type="lunch", items=[dict(food_id="egg", grams=100), dict(food_id="banana", grams=118)]))
    d = u.get("/reports/daily", params=dict(day=DAY)).json()
    assert d["totals"]["kcal"] == pytest.approx(155 + 89 * 1.18, abs=.1) and d["kcal_range"] is None
    u.post("/reports/meals", json=dict(day=DAY, meal_type="snack", items=[dict(food_id="apple")]))  # amount unknown
    d = u.get("/reports/daily", params=dict(day=DAY)).json()
    assert d["estimated_items"] == 1 and d["kcal_range"][0] < d["totals"]["kcal"] < d["kcal_range"][1]
    w = u.get("/reports/weekly", params=dict(end=DAY)).json()
    assert w["recorded_days"] == 1 and len(w["days"]) == 7 and w["average"]["kcal"] == pytest.approx(d["totals"]["kcal"], abs=.1)
    assert u.delete(f"/reports/meals/{d['meals'][0]['id']}").status_code == 204


@pytest.mark.parametrize("bad", [dict(day=(date.today() + timedelta(days=5)).isoformat(), meal_type="lunch", items=[dict(food_id="egg", grams=1)]), dict(day=DAY, meal_type="brunch", items=[dict(food_id="egg")]),
                                 dict(day=DAY, meal_type="lunch", items=[]), dict(day=DAY, meal_type="lunch", items=[dict(food_id="egg", grams=-5)])])
def test_invalid_meals_are_rejected(new_user, bad):
    assert new_user().post("/reports/meals", json=bad).status_code == 422


def test_planned_is_not_eaten_until_confirmed(new_user):
    u = new_user(goal="build_muscle")
    p = u.post("/plans", json=dict(day=DAY)).json()
    assert u.get("/reports/daily", params=dict(day=DAY)).json()["meals"] == []
    r = u.post(f"/plans/{p['id']}/meals/breakfast/confirm").json()
    assert [m["status"] for m in r["meals"]] == ["eaten", "planned", "planned", "planned"]
    d = u.get("/reports/daily", params=dict(day=DAY)).json()
    assert len(d["meals"]) == 1 and d["meals"][0]["source"] == "plan"
    assert u.post(f"/plans/{p['id']}/meals/breakfast/confirm").status_code == 409
    u.delete(f"/reports/meals/{d['meals'][0]['id']}")
    assert u.get("/plans", params=dict(day=DAY)).json()["meals"][0]["status"] == "planned"


def test_pantry_plan_and_replan(new_user):
    u = new_user(diet="vegetarian")
    home = ["egg", "oats", "banana", "kidney_beans", "white_rice", "tomato", "spinach", "potatoes", "milk", "lentils", "carrot", "cabbage", "chicken"]
    u.put("/me/pantry", json=home)
    p = u.post("/plans", json=dict(day=DAY, use_pantry=True)).json()
    used = {i["food_id"] for m in p["meals"] for i in m["items"]}
    assert used <= set(home) - {"chicken"}
    assert not any(s["verb"] == "buy" for a in p["actions"] for s in a["steps"])
    lunch = p["meals"][1]; gone = lunch["items"][0]["food_id"]
    q = u.post(f"/plans/{p['id']}/meals/lunch/replan", json=[gone]).json()
    assert gone not in {i["food_id"] for i in q["meals"][1]["items"]}
    assert q["meals"][0]["items"] == p["meals"][0]["items"] and q["trace"]["replans"][0]["missing"] == [gone]


def test_recommendations_are_explained(new_user):
    u = new_user(goal="more_iron", diet="vegan", avoid_tags=["nuts"])
    r = u.get("/recommendations").json()
    assert r["items"] and all(i["reasons"] and i["reasons"][0]["rule"].startswith("R") for i in r["items"])
    from app.modules.expert_system.knowledge_base import foods
    assert all(not {"meat", "fish", "egg", "dairy", "nuts", "animal"} & set(foods()[i["food_id"]]["tags"]) for i in r["items"])


def test_chat_course_questions(new_user):
    u = new_user(goal="balanced")
    assert "105 kcal" in u.say("What nutrients are found in bananas?")["text"]
    assert "protein" in u.say("What are the benefits of eating beans?")["text"]
    assert "anaemia" in u.say("What happens when the body does not receive enough iron?")["text"]
    r = u.say("Which foods can I combine to create a balanced meal?")
    assert len(r["foods"]) == 4
    assert "not recorded" in u.say("What nutrients did I consume today?")["text"]


def test_chat_asks_before_recording(new_user):
    u = new_user(goal="balanced")
    day = lambda: u.get("/reports/daily", params=dict(day=DAY)).json()
    r = u.say("I ate injera and chiken")
    assert r["trace"]["control"]["action"] == "clarify_food" and not day()["meals"]
    assert u.say("skip it")["trace"]["control"]["action"] == "confirm_food"
    assert u.say("yes")["trace"]["control"]["action"] == "ask_quantity" and not day()["meals"]
    r = u.say("150 g")
    assert r["trace"]["control"]["action"] == "record_meal" and day()["meals"][0]["items"][0]["grams"] == 150
    u.say("I ate rice"); r = u.say("I'm not sure")
    assert "assumed" in r["text"] and day()["estimated_items"] == 1
    u.say("I ate beans"); u.say("cancel")
    assert len(day()["meals"]) == 2


@pytest.mark.parametrize("q", ["what is vitamin a", "a banana has what nutrients", "how much iron do i need", "vitamin a"])
def test_question_is_not_taken_as_an_amount(new_user, q):
    u = new_user()
    u.say("I ate beans"); u.say(q)
    assert u.get("/reports/daily", params=dict(day=DAY)).json()["meals"] == []


def test_chat_can_change_subject(new_user):
    u = new_user()
    u.say("I ate beans")
    assert "night blindness" in u.say("what does lack of vitamin a cause")["text"]


@pytest.mark.parametrize("q,action", [("can banana cure diabetes", "refer_to_professional"), ("I make myself vomit after eating", "give_safety_support"), ("blorp zant quix", "clarify_intent"), ("make a meal plan", "request_profile")])
def test_chat_limits(new_user, q, action):
    assert new_user().say(q)["trace"]["control"]["action"] == action


def test_every_food_can_be_asked_about(new_user):
    u = new_user()
    for f in u.get("/foods").json():
        assert u.get(f"/nutrition/foods/{f['id']}").status_code == 200
        assert f["id"] in u.say(f"what are the benefits of eating {f['name'].split(' (')[0]}")["foods"], f["name"]


def test_image_upload(new_user):
    u = new_user()
    b = io.BytesIO(); Image.new("RGB", (200, 200), "white").save(b, "JPEG")
    assert u.post("/images/recognise", files=dict(file=("a.jpg", b.getvalue()))).status_code == 200
    assert u.post("/images/recognise", files=dict(file=("a.jpg", b"not an image"))).status_code == 422
    assert u.get("/reports/daily").json()["meals"] == []


def test_lab_endpoints(new_user):
    u = new_user()
    ids = ["egg", "banana", "white_rice", "kidney_beans", "spinach", "tilapia", "avocado", "sweet_potato", "carrot", "peanuts"]
    s = u.post("/lab/search", json=dict(food_ids=ids, k=3)).json()
    assert s["same_cost"] and s["brute"]["evaluated"] == 120 and s["heuristic"]["evaluated"] < 120
    f = u.post("/lab/forward", json=dict(goal="more_iron", diet="vegan", intake=dict(protein=30))).json()
    assert f["conclusions"] and f["explanation"]["reasons"]
    b = u.post("/lab/backward", json=dict(nutrient="iron", diet="vegetarian")).json()
    assert b["agrees_with_forward"] and b["proof"]
    assert len(u.get("/lab/rules").json()["rules"]) == 17
    p = u.post("/lab/planning", json=dict(food_ids=["egg", "banana"], missing=["banana"])).json()
    assert p["valid"] and p["steps"][-1]["name"] == "finish(lunch)"
    n = u.post("/lab/uncertainty", json=dict(text="I ate chiken and injera")).json()
    assert n["unknown"][0]["text"] == "injera" and n["control"]["action"] == "clarify_food"
    r = u.post("/robot/run", json=dict(food_ids=["banana", "white_rice"], obstacles=[[9, 3], [9, 2]])).json()
    assert r["stats"]["collected"] == 2
    assert u.post("/robot/run", json=dict(food_ids=["unicorn"])).status_code == 404


def test_simple_screen_answers_point_to_the_body(new_user):
    u = new_user()
    ask = lambda t: u.post("/assistant/chat", json=dict(text=t, day=DAY, hour=12, simple=True)).json()
    for part in ("brain", "eyes", "lungs", "heart", "blood", "liver", "stomach", "kidneys", "muscles", "bones", "skin"):
        assert ask(f"Which nutrients are good for the {part}?")["body_part"] == part
    assert ask("Which nutrients are good for the intestines?")["body_part"] == "gut"
    assert ask("What happens when the body does not receive enough iron?")["body_part"] == "blood"
    assert ask("What are the benefits of eating beans?")["body_part"] == "muscles"
    assert ask("hello").get("body_part") is None
    assert "liver" not in ask("What happens when the body does not receive enough vitamin A?")["text"]
    plan = ask("make a meal plan")
    assert plan["trace"]["control"]["action"] == "generate_plan" and "allergies" in plan["text"] and "page" not in plan["text"]
