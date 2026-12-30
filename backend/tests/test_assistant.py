"""The trained question model, the knowledge about the five foods, the 3D scenes and the saved conversations."""
import json

import pytest

from app.modules.expert_system.nutrients import NUTRIENTS
from app.modules.nlp_assistant.understanding import understand
from app.modules.qa_model.answer import fix_entities, kind_of_question
from app.modules.qa_model.food_kb import FOOD_KB
from app.modules.qa_model.model import classify
from app.modules.qa_model.nutrient_kb import NUTRIENT_KB, PART_NAME
from qa_testset import TEST

FIVE = {"carrot": "carrots", "banana": "bananas", "salmon": "salmon", "milk": "milk", "kidney_beans": "kidney beans"}
EFFECTS = {"intro", "benefit", "harm", "low", "info"}


def good_scene(sc):
    assert sc["title"] and sc["steps"][0]["effect"] == "intro" and set(sc["steps"][0]["parts"]) == set(sc["parts"])
    for st in sc["steps"]:
        assert st["part"] in PART_NAME and st["part"] in sc["parts"] and st["effect"] in EFFECTS and st["title"] and st["text"] and st["say"], st
        assert "{" not in st["text"] + st["say"] and "**" not in st["say"], st
    return sc


# ---------------------------------------------------------------- the model
def test_model_on_unseen_questions():
    wrong = []
    for q, want in TEST:
        u = understand(q); got = classify(u["text"], u["entities"])[0][0]
        if got not in want.split("/"): wrong.append((q, want, got))
    acc = 1 - len(wrong) / len(TEST); print("model alone, unseen questions:", round(acc, 3), wrong)
    assert acc >= .85, wrong


def test_model_with_rules_on_unseen_questions():
    wrong = []
    for q, want in TEST:
        u = fix_entities(understand(q)); got = kind_of_question(u, {})[0]
        if got not in want.split("/"): wrong.append((q, want, got))
    acc = 1 - len(wrong) / len(TEST); print("whole system, unseen questions:", round(acc, 3), wrong)
    assert acc >= .85, wrong


# ---------------------------------------------------------------- the knowledge
def test_knowledge_is_complete():
    assert set(FIVE) <= set(FOOD_KB)
    for f in FIVE:
        k = FOOD_KB[f]["effects"]
        assert sum(not x.startswith("!") for x in k) >= 5 and any(x.startswith("!") for x in k), f
        assert all(x.lstrip("!") in PART_NAME for x in k)
    for n in ("protein", "carbs", "fat", "fiber", "calcium", "iron", "vitamin_a", "vitamin_c", "vitamin_d"):
        k = NUTRIENT_KB[n]
        assert n in NUTRIENTS and k["parts"] and k["much"] and k["little"], n


@pytest.mark.parametrize("food", FIVE)
def test_five_foods(new_user, food):
    u, name = new_user(), FIVE[food]
    r = u.say(f"what do {name} do in the body"); sc = good_scene(r["scene"])
    assert sc["subject"]["id"] == food and {"benefit", "harm"} <= {s["effect"] for s in sc["steps"]} and r["ask"]
    assert "Possible harm" in r["text"]
    for q in ("can they be harmful", "are they safe for babies", "how are they digested", "how much should i eat a day", "do they have protein", "what do they do for my muscles", "how should i store them", "which vitamins do they have"):
        r = u.say(q); assert len(r["text"]) > 40 and food in r.get("foods", [food]), (q, r["text"])
        assert "do not have reliable" not in r["text"] and "Please name" not in r["text"], (q, r["text"])


def test_carrot_example(new_user):
    parts = new_user().say("How do carrots help the human body?")["scene"]["parts"]
    assert {"eyes", "skin"} <= set(parts)


# ---------------------------------------------------------------- questions about nutrition values
LABEL = "Energy 360 / 2000 kcal 18%\nProtein 16.8 / 50 g 34%\nCarbohydrates 46 / 275 g 17%\nFat 11.1 / 78 g 14%\nFiber 0.6 / 28 g 2%"


def test_pasted_nutrition_values(new_user):
    r = new_user().say(LABEL); t = r["text"]
    assert all(x in t for x in ("360", "16.8", "46", "11.1", "0.6")) and good_scene(r["scene"])


def test_which_nutrients_give_energy(new_user):
    r = new_user().say("Which nutrients provide energy to the body?")
    assert all(x in r["text"].lower() for x in ("carbohydrate", "fat", "protein")) and {"muscles", "brain"} & set(r["scene"]["parts"])


@pytest.mark.parametrize("nutrient", ["energy", "protein", "carbohydrates", "fat", "fiber"])
def test_too_much_and_too_little(new_user, nutrient):
    u = new_user()
    much, little = u.say(f"what happens if i get too much {nutrient}"), u.say(f"what happens if i get too little {nutrient}")
    assert any(s["effect"] == "harm" for s in good_scene(much["scene"])["steps"]) and any(s["effect"] == "low" for s in good_scene(little["scene"])["steps"])


# ---------------------------------------------------------------- the 3D view follows the question
@pytest.mark.parametrize("q,parts", [("show me bones and muscles", {"bones", "muscles"}), ("which nutrients support my bones, muscles and heart", {"bones", "muscles", "heart"}), ("show me the brain and the eyes", {"brain", "eyes"}), ("show me the kidneys", {"kidneys"}), ("how does protein help muscles and bones", {"muscles", "bones"})])
def test_parts_are_shown_together(new_user, q, parts):
    sc = good_scene(new_user().say(q)["scene"])
    assert set(sc["parts"]) == parts


@pytest.mark.parametrize("part,word", [("brain", "brain"), ("eyes", "eyes"), ("lungs", "lungs"), ("heart", "heart"), ("blood", "blood"), ("liver", "liver"), ("stomach", "stomach"), ("kidneys", "kidneys"), ("muscles", "muscles"), ("bones", "bones"), ("skin", "skin"), ("gut", "intestines")])
def test_every_part_answers(new_user, part, word):
    assert good_scene(new_user().say(f"Which nutrients are good for the {word}?")["scene"])["parts"] == [part]


def test_talk_without_a_body_part_shows_nothing(new_user):
    r = new_user().say("hello")
    assert r["text"] == "Hello Test! How can I help you today?" and "scene" not in r and "ask" not in r


def test_answers_offer_no_suggestions(new_user):
    u = new_user()
    for q in ("hello", "what are the benefits of milk", "show me the heart"):
        assert "chips" not in u.say(q) and "suggestions" not in u.say(q)


# ---------------------------------------------------------------- "shall I explain?" and follow-up questions
@pytest.mark.parametrize("yes", ["yes", "Yes please", "ok", "sure, go ahead", "yes, explain it"])
def test_agreeing_starts_the_explanation(new_user, yes):
    u = new_user(); sc = u.say("how does salmon help the heart")["scene"]
    r = u.say(yes)
    assert r["explain"] and r["scene"] == sc


def test_declining_does_not(new_user):
    u = new_user(); u.say("how does salmon help the heart")
    assert "explain" not in u.say("no thanks")
    assert "explain" not in u.say("yes")  # the offer is over


def test_new_question_instead_of_yes(new_user):
    u = new_user(); u.say("tell me about bananas")
    r = u.say("show me the muscles")
    assert "explain" not in r and r["scene"]["parts"] == ["muscles"]


def test_follow_up_questions_keep_the_subject(new_user):
    u = new_user(); u.say("Tell me about carrots")
    assert "arrot" in u.say("are they good for my kidneys?")["text"]
    u.say("what is vitamin d")
    assert "rickets" in u.say("what if i have too little of it")["text"]
    assert "almon" in u.say("which foods contain it")["text"]


def test_healthy_is_not_healing(new_user):
    u = new_user()
    assert u.say("how can i keep my liver healthy")["scene"]["parts"] == ["liver"]
    assert u.say("can carrots heal my asthma")["trace"]["control"]["action"] == "refer_to_professional"


@pytest.mark.parametrize("q", ["what is the capital of france", "how much does salmon cost in kigali"])
def test_unknown_is_admitted(new_user, q):
    t = new_user().say(q)["text"]
    assert "outside what I know" in t or "not have reliable information" in t


# ---------------------------------------------------------------- saved conversations
def test_conversations_are_kept_and_continued(new_user):
    u = new_user(); u.say("Tell me about milk"); first = u.chat
    u.say("What is iron for?", new=True); second = u.chat
    assert first != second and [c["id"] for c in u.get("/assistant/conversations").json()] == [second, first]
    u.chat = first; r = u.say("is it good for bones?")
    assert "ilk" in r["text"] and "bones" in r["scene"]["parts"]  # the first subject is still known
    old = u.get(f"/assistant/conversations/{first}").json()
    assert old["title"] == "Tell me about milk" and [m["role"] for m in old["messages"]] == ["user", "assistant"] * 2 and old["messages"][1]["scene"]
    assert u.get("/assistant/conversations").json()[0]["id"] == first  # last used comes first


def test_greeting_does_not_name_the_conversation(new_user):
    u = new_user(); u.say("hello")
    assert u.say("benefits of kidney beans")["title"] == "benefits of kidney beans"


def test_rename_and_delete(new_user):
    u = new_user(); u.say("Tell me about milk"); c = u.chat
    assert u.patch(f"/assistant/conversations/{c}", json=dict(title="Milk notes")).json()["title"] == "Milk notes"
    assert u.patch(f"/assistant/conversations/{c}", json=dict(title="")).status_code == 422
    assert u.delete(f"/assistant/conversations/{c}").status_code == 204 and u.get("/assistant/conversations").json() == []
    assert u.get(f"/assistant/conversations/{c}").status_code == 404


def test_conversations_are_private(new_user):
    a, b = new_user(), new_user(); a.say("Tell me about milk")
    assert b.get("/assistant/conversations").json() == []
    for r in (b.get(f"/assistant/conversations/{a.chat}"), b.delete(f"/assistant/conversations/{a.chat}"), b.patch(f"/assistant/conversations/{a.chat}", json=dict(title="x")), b.post("/assistant/chat", json=dict(text="hi", conversation_id=a.chat))):
        assert r.status_code == 404
    assert len(a.get(f"/assistant/conversations/{a.chat}").json()["messages"]) == 2


def test_old_messages_move_into_a_conversation(new_user):
    """A database from the previous version has messages without a conversation."""
    from sqlalchemy import text

    from app.core.database import engine
    from app.main import upgrade
    u = new_user(); u.say("Tell me about milk"); assert json.dumps(u.get("/me").json())
    upgrade()  # running it again changes nothing
    with engine.connect() as c:
        assert c.execute(text("SELECT COUNT(*) FROM chat_messages WHERE conversation_id IS NULL")).scalar() == 0
