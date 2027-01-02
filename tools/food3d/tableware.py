"""One set of plain tableware for all foods: stoneware bowls and plates, wooden board and bowl, glasses."""
from kit import *
GLAZE = dict(white=("#ece7dd", "#8d7b64"), dark=("#3b3d3c", "#7d7a72"), sand=("#cdbb9f", "#7b6449"), green=("#5f6f5e", "#2f3a31"))


def glaze(kind, P, clay=True):
    """Hand-glazed stoneware: small specks, slightly uneven colour, bare clay at the foot."""
    a, b = GLAZE[kind]; h, w = 512, 1024; nv, nu = P.shape[:2]; r, c = np.meshgrid(np.linspace(0, nv - 1, h), np.linspace(0, nu, w, endpoint=False), indexing="ij"); r0 = np.minimum(r.astype(int), nv - 2); c0 = c.astype(int) % nu; fr, fc = (r - r0)[..., None], (c - c.astype(int))[..., None]
    p = (P[r0, c0] * (1 - fc) + P[r0, (c0 + 1) % nu] * fc) * (1 - fr) + (P[r0 + 1, c0] * (1 - fc) + P[r0 + 1, (c0 + 1) % nu] * fc) * fr
    k = noise(p, .35, 4) * .5 + .5; col = mix(a, np.clip(hexc(a) * .9, 0, 1), k); s = step(.2, .11, cells(p, 2.1)) * (noise(p, .9, 2, seed=3) > -.1) + step(.15, .08, cells(p, 4.5, 2)) * .6
    col = col + (hexc(b) - col) * np.clip(s, 0, .75)[..., None]; foot = step(1.02, .9, p[..., 2]) * step(.55, .62, (r / nv)); return col + (hexc("#a98767") * (1 + .12 * noise(p, 2.5, 3, seed=5))[..., None] - col) * foot[..., None]


def turned(name, inside, outside, kind, seg=72, rough=.32, n=(18, 16)):
    p = np.r_[curve(inside, n[0]), curve(outside, n[1])]; a = np.arange(seg) / seg * 2 * np.pi; r = p[:, :1] * (1 + .004 * np.sin(a * 3 + 1)[None] + .003 * np.sin(a * 5)[None]); P = np.stack([r * np.cos(a), r * np.sin(a), np.repeat(p[:, 1:], seg, 1)], -1)
    return grid(name, P, True, [material(name + "_" + kind, img=image(name + "_" + kind, glaze(kind, P)), rough=rough, coat=.25, tint=False)])


def bowl(kind="white", r=7., h=5.6):
    k, j = r / 7, h / 5.6
    return turned("bowl", [(0, .95 * j), (2 * k, 1.0 * j), (4 * k, 1.55 * j), (5.6 * k, 2.9 * j), (6.45 * k, 4.5 * j), (6.8 * k, 5.45 * j)], [(6.93 * k, 5.6 * j), (7.06 * k, 5.45 * j), (6.85 * k, 4.3 * j), (6 * k, 2.4 * j), (4.5 * k, 1.05 * j), (3.35 * k, .6 * j), (3.25 * k, 0), (2.95 * k, 0), (2.8 * k, .35 * j), (0, .4 * j)], kind)


def plate(kind="white", r=12.):
    k = r / 12
    return turned("plate", [(0, .62), (5 * k, .62), (8.4 * k, .68), (10.3 * k, 1.02), (11.5 * k, 1.85)], [(11.78 * k, 2.02), (11.95 * k, 1.85), (10.7 * k, .85), (8.9 * k, .38), (7.4 * k, .3), (7.3 * k, 0), (6.9 * k, 0), (6.8 * k, .25), (0, .28)], kind, 84)


def oval(o, sx=1., sy=1.): o.data.transform(Matrix.Diagonal((sx, sy, 1, 1))); return o


def board(size=30.): return place(scan("ph:wooden_cutting_board", size, 3500, 1024, rough=.62, bump=.3))


def wood_bowl(size=15., faces=5000): return place(scan("ph:wooden_bowl_02", size, faces, 1024, rough=.45, bump=.3))


def clear(name="glass"): return material(name, (1, 1, 1), rough=.02, glass=True)


def tumbler(r=3.6, h=11., base=.8, t=.2, seg=56, taper=.86):
    b = r * taper
    return lathe("glass", np.r_[curve([(0, base), (b * .7, base), (b - t, base + .5), (r - t, h - .1)], 16), curve([(r - t * .6, h), (r, h - .08), (b + .02, .5), (b - .25, 0), (b * .6, .12), (0, .18)], 16)], seg, clear())


def liquid(r, h, base, top, mat, taper=.86, seg=56, t=.2, foam=None):
    b = r * taper; at = lambda z: (b - t - .015) + (r - b) * (z - base) / (h - base)
    o = lathe("liquid", np.r_[curve([(0, top - .03), (at(top) * .8, top - .03), (at(top) - .08, top), (at(top), top + .1)], 10), curve([(at(top - .1), top - .1), (at((top + base) / 2), (top + base) / 2), (at(base + .6), base + .55), (b * .72, base + .03), (0, base + .02)], 14)], seg, mat); return o


def rest(o, base, x=0, y=0, rot=(0, 0, 0), lift=0.):
    """Puts a food on top of a board or plate without physics."""
    place(o, 0, 0, 0, rot); t = BVHTree.FromPolygons([tuple(p) for p in points(base).tolist()], [tuple(q.vertices) for q in base.data.polygons]); hit = t.ray_cast(V((x, y, 50)), V((0, 0, -1)))[0]; return place(o, x, y, (hit.z if hit else 0) + lift)
