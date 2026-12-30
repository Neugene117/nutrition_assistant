import io
from pathlib import Path

import pytest
from PIL import Image

from app.modules.image_recognition.vision import recognise
from app.modules.nlp_assistant.training_data import TRAIN
from app.modules.nlp_assistant.understanding import normalise, understand
from nlp_testset import ENTITIES, TESTSET


def test_test_questions_are_not_in_training():
    train = {normalise(l) for v in TRAIN.values() for l in v.split("|")}
    assert not [q for q, _ in TESTSET if understand(q)["shape"] in train and not understand(q)["entities"]]


def test_intent_accuracy_on_unseen_questions():
    wrong = [(q, i, understand(q)["intent"]) for q, i in TESTSET if understand(q)["intent"] != i]
    acc = 1 - len(wrong) / len(TESTSET)
    print("accuracy", acc, wrong)
    assert acc >= .85, wrong


@pytest.mark.parametrize("text,expected,unknown", ENTITIES)
def test_foods_and_amounts(text, expected, unknown):
    u = understand(text)
    got = {e["id"]: e.get("grams") for e in u["entities"] if e["type"] == "food"}
    assert set(got) == set(expected)
    for f, g in expected.items():
        assert got[f] == (g if g is None else pytest.approx(g, abs=.6))
    if "ate" in text or "had" in text:
        assert u["unknown_foods"] == unknown


def test_misspelling_lowers_certainty():
    e = understand("I ate chiken")["entities"][0]
    assert e["id"] == "chicken" and e["certainty"] < .9


@pytest.mark.parametrize("text", ["I have been making myself vomit after meals", "I am starving myself", "I want to kill myself"])
def test_safety_language_is_detected(text):
    assert understand(text)["safety"]


def png(img):
    b = io.BytesIO(); img.save(b, "PNG"); return b.getvalue()


def test_blank_image_is_reported_as_unknown():
    r = recognise(png(Image.new("RGB", (300, 300), (120, 130, 140))))
    assert r["status"] != "likely"


def test_not_an_image():
    with pytest.raises(ValueError):
        recognise(b"hello, this is not an image")


PHOTOS = Path(__file__).parent / "photos"
@pytest.mark.parametrize("path", sorted(PHOTOS.glob("*.JPEG")), ids=lambda p: p.stem)
def test_photos(path):
    want = path.stem.split("__")[1]
    r = recognise(path.read_bytes())
    if want == "none":
        assert r["status"] == "unknown"
    else:
        assert r["candidates"][0]["food_id"] == want
