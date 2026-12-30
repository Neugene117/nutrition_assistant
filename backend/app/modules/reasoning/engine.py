"""INFERENCE ENGINE - forward chaining, backward chaining, certainty factors and explanations.

Both strategies read the same rule base. Nothing here knows about nutrition: it only unifies symbols.
"""
from collections import defaultdict
from dataclasses import dataclass, field


def is_var(t):
    return isinstance(t, str) and t.startswith("?")


def substitute(pattern, b):
    return tuple(b.get(t, t) if is_var(t) else t for t in pattern)


def match(pattern, fact, b):
    """Match a pattern against a ground fact. Returns extended bindings or None."""
    if len(pattern) != len(fact):
        return None
    out = b
    for p, f in zip(pattern, fact):
        if is_var(p):
            if p in out:
                if out[p] != f:
                    return None
            else:
                out = {**out, p: f}
        elif p != f:
            return None
    return out


def combine_cf(a, b):
    """MYCIN: two independent supporting pieces of evidence."""
    return a + b * (1 - a)


class FactStore:
    def __init__(self, facts=()):
        self.cf, self.index = {}, defaultdict(list)
        for f in facts:
            self.add(*f) if isinstance(f[0], tuple) else self.add(f)

    def add(self, fact, cf=1.0):
        new = fact not in self.cf
        if new:
            self.index[fact[0]].append(fact)
            for pos, arg in enumerate(fact[1:], 1):
                self.index[(fact[0], pos, arg)].append(fact)
        self.cf[fact] = cf
        return new

    def candidates(self, pattern):
        best = self.index.get(pattern[0], [])
        for pos, arg in enumerate(pattern[1:], 1):
            if not is_var(arg):
                c = self.index.get((pattern[0], pos, arg), [])
                if len(c) < len(best):
                    best = c
        return best

    def query(self, pattern, b=None):
        pattern = substitute(pattern, b or {})
        for fact in list(self.candidates(pattern)):
            m = match(pattern, fact, b or {})
            if m is not None:
                yield m, fact


def _test(op, x, y):
    return x < y if op == "lt" else x > y


def satisfy(premises, store, b=None, used=()):
    """All ways to satisfy a premise list. Yields (bindings, supporting facts)."""
    b = b or {}
    if not premises:
        yield b, used
        return
    head, rest = premises[0], premises[1:]
    if head[0] == "not":
        if not any(True for _ in store.query(head[1], b)):
            yield from satisfy(rest, store, b, used + (("not",) + substitute(head[1], b),))
    elif head[0] in ("lt", "gt"):
        x, y = substitute(head, b)[1:]
        if _test(head[0], x, y):
            yield from satisfy(rest, store, b, used)
    else:
        for b2, fact in store.query(head, b):
            yield from satisfy(rest, store, b2, used + (fact,))


@dataclass
class Derivation:
    rule: dict
    bindings: dict
    premises: tuple
    cf: float


@dataclass
class ForwardResult:
    store: FactStore
    why: dict = field(default_factory=lambda: defaultdict(list))
    trace: list = field(default_factory=list)
    cycles: int = 0


def forward_chain(facts, rules, trace_limit=400):
    """Data-driven inference: keep firing rules until no rule adds a new fact.

    Each cycle: MATCH every rule against working memory, order the conflict set by stage,
    then FIRE each new rule instance once.
    """
    store = FactStore(facts)
    res, fired = ForwardResult(store), set()
    for stage in sorted({r["stage"] for r in rules}):
        active = [r for r in rules if r["stage"] == stage]
        while True:
            res.cycles += 1
            conflict = []
            for r in active:
                for b, used in satisfy(r["IF"], store):
                    key = (r["id"], tuple(sorted(b.items(), key=lambda kv: kv[0])))
                    if key not in fired:
                        conflict.append((r, b, used, key))
            if not conflict:
                break
            for r, b, used, key in conflict:
                fired.add(key)
                cf = r["cf"] * min([store.cf.get(u, 1.0) for u in used if u[0] != "not"] or [1.0])
                fact = substitute(r["THEN"], b)
                new = fact not in store.cf
                store.add(fact, cf if new else combine_cf(store.cf[fact], cf))
                res.why[fact].append(Derivation(r, b, used, cf))
                if len(res.trace) < trace_limit:
                    res.trace.append(dict(cycle=res.cycles, rule=r["id"], name=r["name"], used=[list(u) for u in used], adds=list(fact), new=new, cf=round(store.cf[fact], 3)))
    return res


def explain(result: ForwardResult, fact, label=str, depth=0):
    """EXPLANATION MODULE - rebuilds the chain of rules that led to a conclusion."""
    node = dict(fact=list(fact), cf=round(result.store.cf.get(fact, 0), 3), reasons=[])
    if depth > 5:
        return node
    for d in result.why.get(fact, []):
        node["reasons"].append(dict(rule=d.rule["id"], name=d.rule["name"], text=render(d.rule, d.bindings, label),
                                    because=[explain(result, p, label, depth + 1) for p in d.premises if p[0] != "not" and p in result.why]))
    return node


def render(rule, b, label=str):
    return rule["text"].format(**{k[1:]: label(v) for k, v in b.items()})


# ---------------------------------------------------------------- backward chaining
class BackwardChainer:
    """Goal-driven inference: prove a goal by finding facts, or rules whose THEN part matches it."""

    def __init__(self, facts, rules, max_depth=8, trace_limit=300):
        self.store, self.rules = FactStore(facts), rules
        self.max_depth, self.trace_limit, self.trace, self._n, self.visited = max_depth, trace_limit, [], 0, 0

    def _log(self, depth, kind, text, **kw):
        if len(self.trace) < self.trace_limit:
            self.trace.append(dict(depth=depth, kind=kind, text=text, **kw))

    def ask(self, goal):
        """Distinct ground answers to `goal`, each with certainty and proof tree."""
        goal = tuple(goal)
        out = [dict(goal=list(substitute(goal, b)), cf=cf, proofs=[proof, *proof.get("also", [])]) for b, cf, proof in self._prove(goal, {}, 0, ())]
        return sorted(out, key=lambda a: -a["cf"])

    def _prove(self, goal, b, depth, stack):
        """Each distinct answer once. Evidence from several rules is merged HERE, at the sub-goal it supports,
        so evidence shared by two proofs higher up is not counted twice."""
        goal, merged = substitute(goal, b), {}
        for out, cf, proof in self._derive(goal, b, depth, stack):
            g = substitute(goal, out)
            if g not in merged:
                merged[g] = [out, cf, proof]
            elif proof != merged[g][2]:
                m = merged[g]
                m[1] = combine_cf(m[1], cf)
                m[2] = {**m[2], "also": m[2].get("also", []) + [proof]}
        yield from map(tuple, merged.values())

    def _derive(self, goal, b, depth, stack):
        goal = substitute(goal, b)
        self.visited += 1
        if depth > self.max_depth or goal in stack:
            return
        hits = list(self.store.query(goal, {}))
        if hits:
            self._log(depth, "fact", f"{len(hits)} known fact(s) match", goal=list(goal))
        for m, fact in hits:
            yield {**b, **{k: v for k, v in m.items()}}, self.store.cf[fact], dict(fact=list(fact), by="known fact")
        for r in self.rules:
            if r["THEN"][0] != goal[0] or len(r["THEN"]) != len(goal):
                continue
            self._n += 1
            ren = lambda t, n=self._n: f"{t}#{n}" if is_var(t) else t  # fresh variable names
            head = tuple(map(ren, r["THEN"]))
            rb, back, ok = {}, {}, True
            for h, g in zip(head, goal):  # unify rule head with goal
                if is_var(h):
                    if h in rb and rb[h] != g:
                        ok = False; break
                    rb[h] = g
                    if is_var(g):
                        back[g] = h
                elif is_var(g):
                    back[g] = h
                elif h != g:
                    ok = False; break
            if not ok:
                continue
            rb = {k: v for k, v in rb.items() if not is_var(v)}
            body = [("not", tuple(map(ren, p[1]))) if p[0] == "not" else tuple(map(ren, p)) for p in r["IF"]]
            self._log(depth, "rule", f"Try {r['id']} ({r['name']})", goal=list(goal), subgoals=[_plain(p) for p in r["IF"]])
            for b2, cf, subs in self._prove_all(body, rb, depth + 1, stack + (goal,)):
                out = dict(b)
                for g, h in back.items():
                    out[g] = b2.get(h, h) if is_var(h) else h
                plain = {k.split("#")[0]: v for k, v in b2.items() if k.endswith(f"#{self._n}") or "#" in k}
                names = {t for p in r["IF"] + [r["THEN"]] for t in (p[1] if p[0] == "not" else p) if is_var(t)}
                rbind = {n: b2.get(ren(n)) for n in names if ren(n) in b2}
                yield out, r["cf"] * cf, dict(fact=list(substitute(goal, out)), by=r["id"], name=r["name"], bindings=rbind or plain, because=subs)

    def _prove_all(self, premises, b, depth, stack):
        if not premises:
            yield b, 1.0, []
            return
        head, rest = premises[0], premises[1:]
        if head[0] == "not":
            inner = substitute(head[1], b)
            if next(self._prove(inner, {}, depth, stack), None) is None:
                for b2, cf, s in self._prove_all(rest, b, depth, stack):
                    yield b2, cf, [dict(fact=["not", *inner], by="could not be proven")] + s
        elif head[0] in ("lt", "gt"):
            x, y = substitute(head, b)[1:]
            if _test(head[0], x, y):
                yield from self._prove_all(rest, b, depth, stack)
        else:
            for b1, cf1, p1 in self._prove(head, b, depth, stack):
                for b2, cf2, s in self._prove_all(rest, b1, depth, stack):
                    yield b2, min(cf1, cf2), [p1] + s


def _plain(p):
    return ["not", *p[1]] if p[0] == "not" else list(p)
