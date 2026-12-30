"""BRUTE-FORCE and HEURISTIC SEARCH over food combinations.

Problem : choose k different foods (one serving each) whose totals are closest to nutrition targets.
Cost    : weighted relative distance from calories, protein, carbohydrate and fat targets
          + shortfalls on nutrients to reach (fiber, iron ...) + excess over limits (sodium ...)
          + missing food groups (meal balance) + a preference penalty per food.  0 is perfect.
Both algorithms minimise exactly the same cost, so their results can be compared fairly.
"""
import heapq
import time
from itertools import combinations
from math import comb

from app.modules.expert_system.knowledge_base import amount, foods

MACRO_WEIGHTS = {"kcal": 1.0, "protein": 1.0, "carbs": 0.5, "fat": 0.5}
FLOOR_WEIGHT, CAP_WEIGHT, GROUP_WEIGHT = 0.4, 0.5, 1.2
BALANCED = [{"protein", "dairy", "nuts"}, {"grain", "starchy"}, {"vegetable", "fruit"}]


class Problem:
    def __init__(self, food_ids, targets, k, groups=None, floors=None, caps=None, penalties=None, group_weight=GROUP_WEIGHT):
        self.ids = list(dict.fromkeys(food_ids))
        self.group_weight = group_weight
        self.k, self.targets = k, {n: t for n, t in targets.items() if n in MACRO_WEIGHTS and t}
        self.floors, self.caps = {n: t for n, t in (floors or {}).items() if t}, {n: t for n, t in (caps or {}).items() if t}
        self.groups = BALANCED if groups is None else groups
        self.pen = [(penalties or {}).get(f, 0.0) for f in self.ids]
        self.names = list(self.targets) + list(self.floors) + list(self.caps)
        self.split = (len(self.targets), len(self.targets) + len(self.floors))
        db = foods()
        self.vals = [[amount(db[f], n) for n in self.names] for f in self.ids]
        self.mask = [sum(1 << i for i, g in enumerate(self.groups) if db[f]["group"] in g) for f in self.ids]
        self.goal_t = list(self.targets.values()) + list(self.floors.values()) + list(self.caps.values())

    # interval cost: the lowest cost possible when every total lies somewhere in [lo, hi]
    def _cost(self, lo, hi, covered, may_add, pen):
        a, b = self.split
        c = pen
        for j, t in enumerate(self.goal_t):
            if j < a:
                gap = max(lo[j] - t, t - hi[j], 0.0)
                c += MACRO_WEIGHTS[self.names[j]] * gap / t
            elif j < b:
                c += FLOOR_WEIGHT * max(t - hi[j], 0.0) / t
            else:
                c += CAP_WEIGHT * max(lo[j] - t, 0.0) / t
        if self.groups:
            c += self.group_weight * max(0, len(self.groups) - covered - may_add) / len(self.groups)
        return c

    def cost(self, idx):
        s = [sum(self.vals[i][j] for i in idx) for j in range(len(self.names))]
        m = 0
        for i in idx:
            m |= self.mask[i]
        return self._cost(s, s, m.bit_count(), 0, sum(self.pen[i] for i in idx))

    def describe(self, idx):
        db = foods()
        return dict(foods=[self.ids[i] for i in idx], names=[db[self.ids[i]]["name"] for i in idx], cost=round(self.cost(idx), 4),
                    totals={n: round(sum(self.vals[i][j] for i in idx), 1) for j, n in enumerate(self.names)})


def brute_force(p: Problem, log=12):
    """Examine EVERY combination and remember the best one."""
    t0, best, best_c, steps, n = time.perf_counter(), None, float("inf"), [], 0
    for idx in combinations(range(len(p.ids)), p.k):
        n += 1
        c = p.cost(idx)
        if c < best_c:
            best, best_c = idx, c
            steps.append(dict(checked=n, note="new best", **p.describe(idx)))
        elif n <= 4:
            steps.append(dict(checked=n, note="checked", **p.describe(idx)))
    return dict(algorithm="Brute-force search", optimal=True, evaluated=n, total=comb(len(p.ids), p.k), ms=round((time.perf_counter() - t0) * 1000, 2),
                best=p.describe(best) if best else None, steps=steps[:4] + steps[4:][-log:])


def a_star(p: Problem, log=14, max_nodes=400_000):
    """A* / best-first branch and bound.

    State     : foods chosen so far plus the position of the next food that may be added.
    f = h(n)  : the lowest cost still reachable. For each nutrient the remaining picks can add between
                the sum of the r smallest and the r largest values left, which bounds the final total.
    The bound never overestimates (admissible), so the first complete state taken off the queue is optimal.
    """
    t0, n, k, m = time.perf_counter(), len(p.ids), p.k, len(p.names)
    lo = [[[0.0] * m for _ in range(k + 1)] for _ in range(n + 1)]  # lo[i][r][j]: r smallest among foods i..n-1
    hi = [[[0.0] * m for _ in range(k + 1)] for _ in range(n + 1)]
    pen = [[0.0] * (k + 1) for _ in range(n + 1)]
    for i in range(n):
        ps = sorted(p.pen[i:])
        for r in range(1, min(k, n - i) + 1):
            pen[i][r] = sum(ps[:r])
        for j in range(m):
            col = sorted(v[j] for v in p.vals[i:])
            for r in range(1, min(k, n - i) + 1):
                lo[i][r][j], hi[i][r][j] = sum(col[:r]), sum(col[-r:])

    def bound(sums, mask, pn, nxt, r):
        return p._cost([s + x for s, x in zip(sums, lo[nxt][r])], [s + x for s, x in zip(sums, hi[nxt][r])], mask.bit_count(), r, pn + pen[nxt][r])

    start = (bound([0.0] * m, 0, 0.0, 0, k), 0, (), 0, [0.0] * m, 0, 0.0)
    heap, tick, expanded, generated, steps = [start], 0, 0, 1, []
    while heap:
        f, _, idx, nxt, sums, mask, pn = heapq.heappop(heap)
        expanded += 1
        if len(steps) < log:
            steps.append(dict(expanded=expanded, f=round(f, 4), chosen=[p.ids[i] for i in idx], frontier=len(heap)))
        if len(idx) == k:
            steps.append(dict(expanded=expanded, f=round(f, 4), chosen=[p.ids[i] for i in idx], frontier=len(heap), goal=True))
            return dict(algorithm="Heuristic search (A*)", optimal=True, evaluated=expanded, generated=generated, total=comb(n, k),
                        ms=round((time.perf_counter() - t0) * 1000, 2), best=p.describe(idx), steps=steps)
        r = k - len(idx) - 1
        for i in range(nxt, n - r):
            s2 = [a + b for a, b in zip(sums, p.vals[i])]
            mk, p2 = mask | p.mask[i], pn + p.pen[i]
            tick += 1; generated += 1
            heapq.heappush(heap, (bound(s2, mk, p2, i + 1, r), tick, idx + (i,), i + 1, s2, mk, p2))
        if generated > max_nodes:
            break
    return {**beam_search(p, 60), "algorithm": "Heuristic search (A* stopped at node limit, beam result)", "evaluated": expanded, "generated": generated, "steps": steps}


def beam_search(p: Problem, width=40, log=8):
    """Fast heuristic search for large food lists: keeps only the `width` best partial meals per level. Not guaranteed optimal."""
    t0, n = time.perf_counter(), len(p.ids)
    m, ev, steps = len(p.names), 0, []
    top = [[max((v[j] for v in p.vals), default=0) * r for j in range(m)] for r in range(p.k + 1)]
    beam = [((), [0.0] * m, 0, 0.0)]
    for depth in range(1, p.k + 1):
        nxt, seen, r = [], set(), p.k - depth
        frac = depth / p.k
        for idx, sums, mask, pn in beam:
            for i in range(n):
                key = tuple(sorted(idx + (i,)))
                if i in idx or key in seen:
                    continue
                seen.add(key); ev += 1
                s2, mk, p2 = [a + b for a, b in zip(sums, p.vals[i])], mask | p.mask[i], pn + p.pen[i]
                f = p._cost(s2, [a + b for a, b in zip(s2, top[r])], mk.bit_count(), r, p2)
                a, _ = p.split
                pace = sum(abs(s2[j] - p.goal_t[j] * frac) / p.goal_t[j] for j in range(a)) * (0.3 if r else 0)
                nxt.append((f + pace, key, s2, mk, p2))
        nxt.sort(key=lambda x: x[0])
        beam = [(k, s, mk, pp) for _, k, s, mk, pp in nxt[:width]]
        if beam and len(steps) < log:
            steps.append(dict(level=depth, candidates=len(nxt), kept=len(beam), best=[p.ids[i] for i in beam[0][0]], score=round(nxt[0][0], 3)))
    return dict(algorithm="Heuristic search (beam)", optimal=False, evaluated=ev, total=comb(n, p.k), ms=round((time.perf_counter() - t0) * 1000, 2),
                best=p.describe(beam[0][0]) if beam else None, steps=steps)


def compare(p: Problem, brute_limit=60_000):
    a = a_star(p)
    if comb(len(p.ids), p.k) > brute_limit:
        return dict(brute=None, heuristic=a, note=f"Brute force skipped: {comb(len(p.ids), p.k):,} combinations.")
    b = brute_force(p)
    return dict(brute=b, heuristic=a, same_cost=abs(b["best"]["cost"] - a["best"]["cost"]) < 1e-6,
                reduction=round(100 * (1 - a["evaluated"] / b["evaluated"]), 1))
