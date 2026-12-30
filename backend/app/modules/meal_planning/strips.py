"""CLASSICAL PLANNING (STRIPS) - finds an ordered list of kitchen actions that makes a meal ready.

A state is a set of true propositions. An action has preconditions, an add list and a delete list.
Search: A* forward from the initial state with the admissible h_max heuristic (delete relaxation).
"""
import heapq
from dataclasses import dataclass


@dataclass(frozen=True)
class Action:
    name: str
    pre: frozenset
    add: frozenset
    delete: frozenset = frozenset()
    cost: int = 1
    verb: str = ""
    food: str = ""


def kitchen_actions(food_list, meal, needs_cooking):
    """Ground the operator schemas buy / fetch / wash-or-open / cook / serve / finish for the given foods."""
    F, acts = frozenset, []
    for f in food_list:
        acts += [
            Action(f"buy({f})", F([f"missing({f})"]), F([f"at_home({f})"]), F([f"missing({f})"]), 5, "buy", f),
            Action(f"fetch({f})", F([f"at_home({f})", "cook_ready"]), F([f"on_counter({f})"]), F([f"at_home({f})"]), 1, "fetch", f),
            Action(f"prepare({f})", F([f"on_counter({f})"]), F([f"clean({f})"]), F(), 1, "prepare", f)]
        if needs_cooking(f):
            acts += [Action(f"cook({f})", F([f"clean({f})", "stove_on"]), F([f"ready({f})"]), F(), 1, "cook", f)]
        else:
            acts += [Action(f"portion({f})", F([f"clean({f})"]), F([f"ready({f})"]), F(), 1, "portion", f)]
        acts.append(Action(f"serve({f},{meal})", F([f"ready({f})"]), F([f"served({f},{meal})"]), F([f"ready({f})"]), 1, "serve", f))
    acts.append(Action("light_stove", F(["cook_ready"]), F(["stove_on"]), F(), 1, "light_stove"))
    acts.append(Action("wash_hands", F(), F(["cook_ready"]), F(), 1, "wash_hands"))
    acts.append(Action(f"finish({meal})", F(f"served({f},{meal})" for f in food_list), F([f"meal_ready({meal})"]), F(["stove_on"]), 1, "finish"))
    return acts


def h_max(state, goal, actions):
    cost = {p: 0 for p in state}
    changed = True
    while changed:
        changed = False
        for a in actions:
            if all(p in cost for p in a.pre):
                c = a.cost + max((cost[p] for p in a.pre), default=0)
                for p in a.add:
                    if c < cost.get(p, 1e9):
                        cost[p], changed = c, True
    return max((cost.get(g, float("inf")) for g in goal), default=0)


def plan(initial, goal, actions, max_nodes=60_000):
    init, goal = frozenset(initial), frozenset(goal)
    heap, tick, best, expanded = [(h_max(init, goal, actions), 0, 0, init, ())], 0, {init: 0}, 0
    while heap:
        f, _, g, s, path = heapq.heappop(heap)
        if g > best.get(s, 1e9):
            continue
        expanded += 1
        if goal <= s:
            return dict(found=True, actions=list(path), cost=g, expanded=expanded, generated=tick + 1, initial=sorted(init), goal=sorted(goal))
        if expanded > max_nodes:
            break
        for a in actions:
            if a.pre <= s and not a.add <= s:
                s2, g2 = (s - a.delete) | a.add, g + a.cost
                if g2 < best.get(s2, 1e9):
                    h = h_max(s2, goal, actions)
                    if h == float("inf"):
                        continue
                    best[s2] = g2; tick += 1
                    heapq.heappush(heap, (g2 + h, tick, g2, s2, path + (a,)))
    return dict(found=False, actions=[], cost=None, expanded=expanded, generated=tick + 1, initial=sorted(init), goal=sorted(goal))


def validate(initial, goal, actions):
    """Independent check: run the plan step by step and confirm every precondition and the goal."""
    s = set(initial)
    for a in actions:
        if not a.pre <= s:
            return False, f"{a.name} is missing {sorted(a.pre - s)}"
        s = (s - a.delete) | a.add
    return set(goal) <= s, "goal reached" if set(goal) <= s else "goal not reached"
