"""VIRTUAL KITCHEN ROBOT - perceive, localise, plan a path (A*), move, sense obstacles, replan, report.

Software simulation only. The robot knows the fixed furniture map. Extra obstacles are unknown to it
until its sensor (range 2 cells, blocked by furniture) sees them; then it updates its map and replans.
"""
import heapq
from collections import deque

from app.modules.expert_system.knowledge_base import foods

W, H, SENSE = 14, 10, 2
FURNITURE = {  # name: (x, y, width, depth)
    "fridge": (0, 0, 2, 1), "stove": (3, 0, 2, 1), "counter": (5, 0, 4, 1), "pantry": (12, 0, 2, 2),
    "shelf": (13, 4, 1, 4), "fruit_stand": (0, 5, 1, 3), "island": (5, 4, 4, 2), "table": (3, 8, 3, 1), "basket": (9, 9, 3, 1)}
STORAGE = {"dairy": "fridge", "protein": "fridge", "fat": "shelf", "sweet": "shelf", "nuts": "shelf", "grain": "pantry",
           "starchy": "basket", "vegetable": "basket", "fruit": "fruit_stand", "fast_food": "counter"}
DROP, HOME = "island", (2, 3)
BLOCKED = {(x + i, y + j) for x, y, w, d in FURNITURE.values() for i in range(w) for j in range(d)}


def neighbours(c):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c[0] + dx, c[1] + dy)
        if 0 <= n[0] < W and 0 <= n[1] < H:
            yield n


def a_star(start, goals, walls):
    """Shortest 4-connected path to any goal cell. Heuristic: Manhattan distance to the nearest goal (admissible)."""
    goals = {g for g in goals if g not in walls}
    if not goals:
        return None, 0
    h = lambda c: min(abs(c[0] - g[0]) + abs(c[1] - g[1]) for g in goals)
    heap, came, cost, n = [(h(start), 0, 0, start)], {start: None}, {start: 0}, 0
    tick = 0
    while heap:
        _, _, g, c = heapq.heappop(heap)
        if g > cost[c]:
            continue
        n += 1
        if c in goals:
            path = []
            while c:
                path.append(c); c = came[c]
            return path[::-1], n
        for m in neighbours(c):
            if m not in walls and g + 1 < cost.get(m, 1e9):
                cost[m], came[m] = g + 1, c
                tick -= 1  # newest first on ties keeps the search narrow
                heapq.heappush(heap, (g + 1 + h(m), tick, g + 1, m))
    return None, n


def bfs(start, goals, walls):
    """Uninformed baseline used to check A* and to compare explored cells."""
    q, dist, n = deque([start]), {start: 0}, 0
    while q:
        c = q.popleft(); n += 1
        if c in goals:
            return dist[c], n
        for m in neighbours(c):
            if m not in walls and m not in dist:
                dist[m] = dist[c] + 1; q.append(m)
    return None, n


def place_foods(food_ids):
    """Each food stands on a cell of the storage unit for its food group."""
    db, used, out = foods(), {}, []
    for f in dict.fromkeys(food_ids):
        s = STORAGE[db[f]["group"]]
        x, y, w, d = FURNITURE[s]
        cells = [(x + i, y + j) for i in range(w) for j in range(d)]
        k = used.get(s, 0); used[s] = k + 1
        out.append(dict(food_id=f, name=db[f]["name"], storage=s, cell=list(cells[k % len(cells)]), layer=k // len(cells), model=db[f]["model"], color=db[f]["color"]))
    return out


def access_cells(cells):
    return {n for c in cells for n in neighbours(tuple(c)) if n not in BLOCKED}


def _line(a, b):
    """Cells on the straight line between a and b (for sensor line of sight)."""
    n = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
    return [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(1, n)]


def layout():
    return dict(width=W, height=H, furniture=[dict(name=k, x=x, y=y, w=w, d=d) for k, (x, y, w, d) in FURNITURE.items()], home=list(HOME), sensor_range=SENSE)


def simulate(food_ids, obstacles=(), start=HOME):
    hidden = {tuple(o) for o in obstacles if 0 <= o[0] < W and 0 <= o[1] < H} - BLOCKED - {tuple(start)}
    items = place_foods(food_ids)
    pos, known, log, frames = tuple(start), set(BLOCKED), [], []
    stats = dict(moves=0, replans=0, explored=0, collisions=0, collected=0, unreachable=[])
    seen_items = set()

    def say(kind, text, **kw):
        log.append(dict(step=len(frames), kind=kind, text=text, **kw))

    def frame(event, path=(), carry=None, target=None):
        frames.append(dict(pos=list(pos), event=event, path=[list(c) for c in path], carry=carry, target=target, known=[list(c) for c in sorted(known - BLOCKED)]))

    def perceive():
        new = []
        for x in range(pos[0] - SENSE, pos[0] + SENSE + 1):
            for y in range(pos[1] - SENSE, pos[1] + SENSE + 1):
                c = (x, y)
                if c != pos and not any(l in BLOCKED or l in hidden for l in _line(pos, c)):
                    if c in hidden and c not in known:
                        known.add(c); new.append(c)
                    for it in items:
                        if tuple(it["cell"]) == c and it["food_id"] not in seen_items:
                            seen_items.add(it["food_id"]); say("perceive", f"I see {it['name']} on the {it['storage'].replace('_', ' ')}.")
        return new

    def travel(goals, label, carry, target):
        nonlocal pos
        for c in perceive():
            say("obstacle", f"Obstacle seen at {c}. Map updated.")
        path, n = a_star(pos, goals, known); stats["explored"] += n
        if path is None:
            return False
        say("plan", f"Path to {label}: {len(path) - 1} steps, {n} cells explored by A*.")
        frame("plan", path, carry, target)
        while pos not in goals or pos in known:
            path = path[1:]
            nxt = path[0]
            if nxt in hidden:  # safety check: never expected, because the sensor looks ahead
                stats["collisions"] += 1; return False
            pos = nxt; stats["moves"] += 1
            new = perceive()
            frame("move", path, carry, target)
            if new:
                say("obstacle", f"At {pos}: obstacle seen at {', '.join(map(str, new))}. Map updated.")
                if any(c in known for c in path[1:]):
                    path, n = a_star(pos, goals, known); stats["explored"] += n; stats["replans"] += 1
                    if path is None:
                        return False
                    say("replan", f"The path is blocked. New path: {len(path) - 1} steps.")
                    frame("replan", path, carry, target)
        return True

    say("localise", f"My position is {pos}. I have {len(items)} food(s) to collect.")
    todo = list(items)
    x, y, w, d = FURNITURE[DROP]
    drop = access_cells([(x + i, y + j) for i in range(w) for j in range(d)])
    while todo:
        # choose the closest remaining food by true path length on the known map
        ranked = sorted(((len(p) if (p := a_star(pos, access_cells([it["cell"]]), known)[0]) else 1e6, i) for i, it in enumerate(todo)))
        it = todo.pop(ranked[0][1])
        say("target", f"Target received: {it['name']} at {tuple(it['cell'])}.")
        if not travel(access_cells([it["cell"]]), it["name"], None, it["food_id"]):
            stats["unreachable"].append(it["food_id"]); say("fail", f"I cannot reach {it['name']}: every route is blocked."); frame("fail"); continue
        say("arrive", f"Reached {it['name']}. Picking it up at {pos}."); frame("pick", (), it["food_id"], it["food_id"])
        if travel(drop, "the kitchen island", it["food_id"], None):
            stats["collected"] += 1; say("deliver", f"{it['name']} delivered to the island."); frame("drop", (), None, it["food_id"])
        else:
            stats["unreachable"].append(it["food_id"]); say("fail", "I cannot reach the island."); frame("fail")
    say("done", f"Finished: {stats['collected']} of {len(items)} foods delivered in {stats['moves']} moves with {stats['replans']} replans.")
    frame("done")
    return dict(layout=layout(), items=items, obstacles=[list(c) for c in sorted(hidden)], frames=frames, log=log, stats=stats)
