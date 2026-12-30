"""Sentence encoder: MiniLM (all-MiniLM-L6-v2, Apache 2.0) with ONNX Runtime. Runs offline on the processor.

It turns a sentence into 384 numbers so that sentences with a similar meaning get similar numbers.
"""
import re
import unicodedata
from functools import lru_cache

import numpy as np

from app.core.config import DATA

DIR = DATA / "qa"


@lru_cache
def _vocab():
    return {w: i for i, w in enumerate((DIR / "vocab.txt").read_text(encoding="utf-8").splitlines())}


@lru_cache
def _session():
    import onnxruntime as ort
    o = ort.SessionOptions(); o.intra_op_num_threads = 4; o.log_severity_level = 3
    return ort.InferenceSession(str(DIR / "minilm.onnx"), o, providers=["CPUExecutionProvider"])


def tokenize(text, limit=64):
    """WordPiece: split into known word pieces, longest first."""
    v = _vocab()
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    ids = []
    for w in re.findall(r"\w+|[^\w\s]", text):
        start, piece = 0, []
        while start < len(w):
            end = len(w)
            while end > start and (("##" if start else "") + w[start:end]) not in v:
                end -= 1
            if end == start:
                piece = [v["[UNK]"]]; break
            piece.append(v[("##" if start else "") + w[start:end]]); start = end
        ids += piece
    return [v["[CLS]"], *ids[:limit - 2], v["[SEP]"]]


def encode(texts):
    out, s = [], _session()
    names = {i.name for i in s.get_inputs()}
    tok = [tokenize(x) for x in texts]
    order = sorted(range(len(tok)), key=lambda i: len(tok[i]))  # similar lengths together: less padding
    for k in range(0, len(texts), 32):
        t = [tok[i] for i in order[k:k + 32]]; n = max(map(len, t))
        ids = np.array([x + [0] * (n - len(x)) for x in t], "i8"); mask = (ids > 0).astype("i8")
        feed = {a: v for a, v in dict(input_ids=ids, attention_mask=mask, token_type_ids=np.zeros_like(ids)).items() if a in names}
        h = s.run(None, feed)[0]
        e = (h * mask[..., None]).sum(1) / mask.sum(1, keepdims=True)
        out.append(e / np.linalg.norm(e, axis=1, keepdims=True))
    r = np.empty((len(texts), out[0].shape[1]), "f4"); r[order] = np.concatenate(out)
    return r
