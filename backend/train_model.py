"""Trains the question model and measures it on questions it has never seen.   python train_model.py

Writes app/data/qa/question_model.npz (the network) and app/data/qa/training_report.json (the results).
"""
import json, random, sys, time
from pathlib import Path
import numpy as np
from sklearn.neural_network import MLPClassifier
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "tests")]
from app.modules.nlp_assistant.understanding import find_entities, attach_quantities, normalise
from app.modules.qa_model import model as M
from app.modules.qa_model.questions import QUESTIONS

random.seed(7)
BEFORE = ["", "", "please ", "can you tell me ", "i want to know ", "hi, ", "so ", "my friend asked "]
AFTER = ["", "", " please", "?", " for me", " in simple words"]


def typo(s):
    i = random.randrange(1, max(2, len(s) - 2))
    return random.choice([s[:i] + s[i + 1:], s[:i] + s[i + 1:i + 2] + s[i:i + 1] + s[i + 2:], s[:i] + s[i] + s[i:]])


FILL = dict(F=["carrots", "a banana", "bananas", "salmon", "milk", "kidney beans", "beans", "carrot", "banana", "mango", "rice", "eggs", "spinach"],
            N=["protein", "iron", "calcium", "vitamin c", "fiber", "potassium", "vitamin a", "vitamin d", "carbohydrates", "fat", "sodium", "zinc", "magnesium", "folate", "vitamin b12"],
            B=["bones", "muscles", "eyes", "heart", "brain", "skin", "liver", "kidneys", "lungs", "stomach", "blood", "intestines"])
TYPE = dict(F="food", N="nutrient", B="body")


def row(line):
    """One template -> the sentence with real names, the neutral sentence, and its clues."""
    w = line.split(); last = {}
    def real(x):
        if x not in FILL: return x
        last[x] = random.choice([o for o in FILL[x] if o != last.get(x)]); return last[x]
    ents = [dict(type=TYPE[x]) for x in w if x in TYPE]
    return " ".join(map(real, w)), " ".join(M.WORD[TYPE[x]] if x in TYPE else x for x in w), M.clues(ents)


R, T, C, Y = [], [], [], []
for label, lines in QUESTIONS.items():
    for l in lines.split("|"):
        for k in range(4):
            r, t, c = row(l.strip())
            b, a = (random.choice(BEFORE), random.choice(AFTER)) if k else ("", "")
            r, t = b + r + a, b + t + a
            R.append(typo(r) if k == 3 else r); T.append(t); C.append(c); Y.append(label)
t0 = time.time(); X = M.features(R, T, C); print(f"{len(QUESTIONS)} kinds, {len(T)} training questions, encoded in {time.time() - t0:.0f}s", flush=True)
net = MLPClassifier((128,), alpha=1e-2, learning_rate_init=2e-3, max_iter=45, batch_size=64, random_state=3, early_stopping=False).fit(X, np.array(Y))
np.savez_compressed(M.WEIGHTS, classes=np.array(net.classes_, dtype="U20"), layers=len(net.coefs_), **{f"w{i}": w.astype("f4") for i, w in enumerate(net.coefs_)}, **{f"b{i}": b.astype("f4") for i, b in enumerate(net.intercepts_)})
M._net.cache_clear()

def measure(questions):
    wrong = []
    for q, want in questions:
        t = normalise(q); e = find_entities(t); attach_quantities(t, e); got = M.classify(t, e)
        if got[0][0] not in want.split("/"): wrong.append((q, want, got))
    return 1 - len(wrong) / len(questions), wrong


from qa_devset import TEST as DEV
from qa_testset import TEST
dev, w1 = measure(DEV); acc, w2 = measure(TEST)
print(f"tuning set {dev:.1%} of {len(DEV)}; final unseen test {acc:.1%} of {len(TEST)}; {time.time() - t0:.0f}s")
for w in w1 + ["---"] + w2: print("  ", w)
(M.WEIGHTS.parent / "training_report.json").write_text(json.dumps(dict(kinds=len(QUESTIONS), training_questions=len(T), tuning_questions=len(DEV), tuning_accuracy=round(dev, 3), test_questions=len(TEST), test_accuracy=round(acc, 3), network=[773, 128, len(net.classes_)], encoder="all-MiniLM-L6-v2 (8-bit)"), indent=1))
