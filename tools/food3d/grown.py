"""Beans, grains, seeds, nuts and leaves: modelled piece by piece, then poured into a bowl with real physics."""
from kit import *
from tableware import *


# ------------------------------------------------------------ one piece
def bean(L, W, H, bend=0., notch=0., power=2.2, taper=0., rough=0., seed=0, f=2.):
    """A bean, seed or grain: length, width and height in cm."""
    def g(u, v):
        th = np.pi * np.asarray(v, "f8"); c, s = np.cos(th), np.sin(th); t = -np.sign(c) * np.abs(c) ** (2 / power); s = np.abs(s) ** (2 / power); a = 2 * np.pi * np.asarray(u); w = s * (1 + taper * t)
        x, y, z = t * L / 2, w * np.cos(a) * W / 2, w * np.sin(a) * H / 2
        y = y + bend * W * (t ** 2 - .33) - notch * W * np.exp(-(t / .32) ** 2) * np.maximum(np.cos(a), 0) ** 3 * s
        if rough: k = 1 + rough * noise(np.stack([x, y, z], -1) / L, f, 2, seed=seed); y, z = y * k, z * k
        return x, y, z
    return g


def eye(p, u, v, size=(.13, .07)):
    """Distance from the 'eye' of a bean (where it hung in the pod)."""
    a = (np.asarray(u) + .5) % 1 - .5; return np.sqrt(((np.asarray(v) - .5) / size[0]) ** 2 + (a / size[1]) ** 2)


def kinds(name, shapes, color, rough=.35, bump=.1, coat=0., nu=12, nv=9, px=(256, 128), sss=0., grain=None):
    m = material(name, img=image(name, paint(shapes[0], color, *px)), rough=rough, bump=bump, coat=coat, sss=sss); return [surf(name, s, nu, nv, m) for s in shapes]


def away(ks):
    for k in ks: bpy.data.objects.remove(k)


def base(r, edge, top, color, mat_rough=.8):
    """A hidden mound inside the bowl: the pieces lie on it, so only the layers that can be seen have to be calculated."""
    return lathe("mound", np.r_[curve([(0, top), (r * .45, top * .97 + edge * .03), (r * .8, edge + (top - edge) * .45), (r, edge)], 10), [(r * .96, edge - .3), (0, edge - .35)]], 32, material("mound", color, rough=mat_rough, tint=False))


def filled(ks, n, kind="white", r=7., h=5.6, edge=None, top=None, color="#333333", spill=0, tint=.12, vessel=None, **kw):
    b = vessel or bowl(kind, r, h); k = r / 7; edge = edge or h * .68; top = top or h * .86; m = base(6.35 * k if not vessel else r * .9, edge, top, color)
    items = pour(ks, n, b, r=r * .74, z=h + .8, solid=(m,), spill=spill, spill_r=(r * 1.1, r * 1.32), keep_r=r * 1.52, tint=tint, **kw); away(ks); return [b, m] + items


def wood_turned(r=7., h=5.2, pic="Wood049"):
    """A bowl turned from one piece of wood, with the photo of real wood running through it."""
    im = shrink(bpy.data.images.load(f"{SRC}/acg/{pic}/{pic}_2K-JPG_Color.jpg"), 1024, levels(.92, .92, 1.08)); used[pic] = dict(name=pic, by="ambientCG", licence="CC0", url=f"https://ambientcg.com/view?id={pic}")
    k, j = r / 7, h / 5.6; p = np.r_[curve([(0, 1. * j), (2.4 * k, 1.1 * j), (4.6 * k, 1.9 * j), (5.9 * k, 3.4 * j), (6.5 * k, 5.35 * j)], 18), curve([(6.72 * k, 5.6 * j), (7 * k, 5.4 * j), (6.7 * k, 3.6 * j), (5.5 * k, 1.5 * j), (3.9 * k, .25 * j), (3.5 * k, 0), (0, .05)], 16)]
    o = lathe("wood", p, 64, material("wood", img=im, rough=.42, bump=.25, coat=.1, tint=False)); co = points(o); me = o.data; L = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", L); q = co[L]
    me.uv_layers[0].data.foreach_set("uv", np.stack([q[:, 0] / 17 + .5, (q[:, 1] + q[:, 2] * .8) / 17 + .5], -1).astype("f4").ravel()); return o


# ------------------------------------------------------------ beans and pulses
@food("kidney_beans", az=0, el=36)
def kidney_beans():
    sh = [bean(1.72 * a, .86, .74, .16 * b, .13, 2.3, taper=t) for a, b, t in ((1, 1, .04), (.93, 1.2, -.03), (1.06, .85, .05))]
    def col(p, u, v): c = mix("#43100f", "#7c231c", noise(p, 1.6, 4) * .5 + .5); c = mix(c, "#9a3a29", step(.35, .9, noise(p, 3.4, 3, seed=2)) * .5); e = eye(p, u, v, (.085, .04)); c = mix(c, "#2c0808", step(1.7, 1.15, e)); return mix(c, "#d8bda0", step(1.1, .8, e))
    return filled(kinds("kidney", sh, col, .3, .05, .35, 10, 8), 290, "white", color="#3a0f0e", spill=4)


@food("black_beans", az=0, el=36)
def black_beans():
    sh = [bean(1.18 * a, .74, .64, .09, .06, 2.3) for a in (1, .92, 1.07)]
    def col(p, u, v): c = mix("#110d0e", "#2b2022", noise(p, 2, 4) * .5 + .5); e = eye(p, u, v, (.1, .045)); return mix(c, "#e9e2d6", step(1.1, .8, e))
    return filled(kinds("black", sh, col, .28, .05, .35, 9, 7), 420, "sand", 6.4, 5.2, color="#0e0b0b", spill=5)


@food("soybeans", az=0, el=36)
def soybeans():
    sh = [bean(1.05 * a, .82, .76, .03, .02, 2.1, rough=.03) for a in (1, .93, 1.05)]
    def col(p, u, v): c = mix("#c69a55", "#e6c98c", noise(p, 1.8, 4) * .5 + .5); e = eye(p, u, v, (.12, .035)); return mix(c, "#8a6536", step(1.1, .75, e) * .8)
    return filled(kinds("soy", sh, col, .34, .08, .25, 9, 7), 400, "dark", 6.4, 5.2, color="#6b4d22", spill=5)


@food("chickpeas", az=0, el=36)
def chickpeas():
    def chick(s, k):
        def g(u, v):
            a, th = 2 * np.pi * np.asarray(u), np.pi * np.asarray(v, "f8"); r = .56 * s * (1 + .05 * np.cos(2 * a) * np.sin(th) ** 2 + .035 * np.cos(3 * a + k)); beak = np.exp(-((th - .25) / .34) ** 2); groove = np.exp(-(np.sin(a / 2) / .16) ** 2) * np.sin(th) ** 1.2 * .055
            r = r * (1 + .3 * np.exp(-(th / .33) ** 2) - groove); n_ = np.stack([np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th)], -1); r = r * (1 + .035 * noise(n_, 2.4, 3, seed=k)); return (r * n_[..., 0], r * n_[..., 1] * .96, r * n_[..., 2] * (1 + .02 * beak))
        return g
    def col(p, u, v): c = mix("#c08d4b", "#e8c888", noise(p, 2.2, 4) * .55 + .5); return mix(c, "#a8733a", step(.9, 1, np.asarray(v) * 0 + (1 - np.asarray(v))) * .5)
    return filled(kinds("chick", [chick(1, 1), chick(.92, 2), chick(1.07, 3)], col, .42, .15, .15, 11, 8), 330, "dark", 6.6, 5.3, color="#6b4a22", spill=4)


@food("lentils", az=0, el=38)
def lentils():
    sh = [bean(.64 * a, .62 * a, .27, 0, 0, 2.05) for a in (1, .9, 1.08)]
    def col(p, u, v): c = mix("#5d4a25", "#94793f", noise(p, 4, 4) * .6 + .5); return mix(c, "#3c2f17", step(.25, .6, noise(p, 9, 2, seed=4)) * .7)
    return filled(kinds("lentil", sh, col, .45, .08, .1, 8, 6), 900, "white", 5.6, 4.6, color="#3c2f18", spill=12, tint=.2)


@food("green_peas", az=0, el=36)
def green_peas():
    def pea(s, k):
        def g(u, v): a, th = 2 * np.pi * np.asarray(u), np.pi * np.asarray(v, "f8"); n_ = np.stack([np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th)], -1); d = np.exp(-(((n_ - np.array([.7, .4, .59])) ** 2).sum(-1)) / .12) * .1; r = .45 * s * (1 + .018 * noise(n_, 3, 2, seed=k) - d); return r * n_[..., 0], r * n_[..., 1], r * n_[..., 2]
        return g
    def col(p, u, v): c = mix("#4f8a1d", "#86b93b", noise(p, 2.4, 4) * .5 + .5); return mix(c, "#a9cf62", step(.45, .9, noise(p, 5, 2, seed=3)) * .5)
    return filled(kinds("pea", [pea(1, 1), pea(.9, 2), pea(1.06, 3)], col, .3, .06, .3, 10, 7, sss=.15), 420, "white", 6.4, 5.2, color="#2f5411", spill=6)


# ------------------------------------------------------------ nuts and seeds
@food("almonds", az=0, el=36)
def almonds():
    a = [scan("almond_a", s, 240, 512, rough=.6, bump=.5, grade=lambda c: np.clip(levels(1.02, 1.05, .74)(c) * np.array((.98, .98, .95)), 0, 1)) for s in (2.35, 2.15)]; return filled(a, 150, color="#4a2a14", vessel=wood_turned(), r=6.6, h=5.2, spill=4, tint=.14)


@food("cashews", az=0, el=36)
def cashews():
    def cash(s, k):
        def g(u, v):
            th = np.pi * np.asarray(v, "f8"); t = -np.cos(th); q = np.abs(np.sin(th)) ** .82; a = 2 * np.pi * np.asarray(u); w = q * (1 + .22 * t) * s; ang = t * 1.45; R = .72 * s; rr = R + w * np.cos(a) * .42; z = w * np.sin(a) * .36; z = z * (1 + .05 * np.sin(ang * 2 + k)); return rr * np.sin(ang), -rr * np.cos(ang) + R * .7, z
        return g
    def col(p, u, v): c = mix("#dcbf8c", "#f1e0bd", noise(p, 1.5, 4) * .55 + .5); c = mix(c, "#b98549", step(.25, .85, noise(p, 1.1, 3, seed=6)) * .45); return mix(c, "#c39a60", np.exp(-((((np.asarray(u) + .5) % 1) - .5) / .03) ** 2) * .45)
    return filled(kinds("cashew", [cash(1, 0), cash(.92, 1), cash(1.08, 2)], col, .5, .12, .05, 10, 11), 170, color="#7d5c33", vessel=wood_turned(), r=6.6, h=5.2, spill=4, tint=.1)


@food("peanuts", az=0, el=36)
def peanuts():
    g = lambda c: np.clip(levels(1.16, 1.12, .92)(c) * np.array((1.07, .97, .87)), 0, 1); a = [scan(f"peanut_{n}", s, 520, 512, rough=.75, bump=.7, grade=g) for n, s in (("005", 3.9), ("019", 3.7), ("007", 4.1))]; k = scan("peanut_013", 1.55, 220, 256, rough=.5, bump=.3, grade=levels(1, .9, 1.5, .2))
    b, m, *it = filled(a, 54, color="#6f5230", vessel=wood_turned(7.4, 5.4), r=7, h=5.4, spill=2, tint=.1)
    return [b, m] + it + [place(copy(k), x=x, y=y, z=0, rot=(r, r * 2, r * 3)) for x, y, r in ((-4.2, -7.6, 10), (-2.6, -8.4, 80), (3.6, -8.2, 140))] + [bpy.data.objects.remove(k)]


@food("sunflower_seeds", az=0, el=38)
def sunflower_seeds():
    sh = [bean(1.32 * a, .68 * a, .36, 0, 0, 1.75, taper=.38) for a in (1, .92, 1.06)]
    def col(p, u, v): a = np.asarray(u) * 2 * np.pi; s = np.cos(a * 9 + noise(p * np.array([.3, 2, 2]), 2, 2) * 1.5); c = mix("#1b1a1b", "#e9e4da", step(.28, .6, s) * step(.02, .2, np.asarray(v)) * (.75 + .25 * noise(p, 5, 2))); return mix(c, "#8b8378", step(.1, 0, np.asarray(v)) * .6)
    return filled(kinds("sunflower", sh, col, .55, .12, 0, 10, 7), 420, color="#1d1a18", vessel=wood_turned(6.2, 4.6), r=5.9, h=4.6, spill=10, tint=.08)


@food("pumpkin_seeds", az=0, el=38)
def pumpkin_seeds():
    sh = [bean(1.28 * a, .74 * a, .22, 0, 0, 1.9, taper=.3) for a in (1, .9, 1.07)]
    def col(p, u, v): c = mix("#55662b", "#8c9a4b", noise(p * np.array([.6, 3, 3]), 1.8, 4) * .6 + .5); c = mix(c, "#39451d", step(.7, 1., np.abs(np.cos(np.asarray(u) * 2 * np.pi))) * .55); return mix(c, "#c9c38a", step(.12, 0., np.asarray(v)) * .7)
    return filled(kinds("pepita", sh, col, .42, .1, .12, 10, 7), 470, "sand", 6, 4.8, color="#2f3a18", spill=10, tint=.16)


@food("chia", az=0, el=40)
def chia():
    sh = [bean(.27 * a, .18 * a, .14, 0, 0, 2.1) for a in (1, .92, 1.06)]
    def col(p, u, v): c = mix("#3b3632", "#8d8379", noise(p, 9, 3) * .9 + .45); return mix(c, "#1d1a18", step(.1, .5, noise(p, 16, 2, seed=2)) * .8)
    return filled(kinds("chia", sh, col, .35, .05, .2, 7, 5, (128, 64)), 820, "white", 2.7, 2.2, color="#37322e", spill=26, tint=.3, top=1.9, edge=1.55, drop=-300, ball=True, damp=.4)


# ------------------------------------------------------------ grains
@food("white_rice", az=0, el=36)
def white_rice():
    sh = [bean(.82 * a, .27, .24, b, 0, 2.5) for a, b in ((1, .1), (.9, .22), (1.06, -.06))]
    def col(p, u, v): return mix("#e9e4d6", "#fdfcf8", noise(p, 3.5, 3) * .6 + .6)
    return filled(kinds("rice", sh, col, .38, .05, .15, 7, 7, (128, 64), sss=.2), 1250, "dark", 5.4, 4.4, color="#cfc8b8", spill=9, tint=.05)


@food("brown_rice", az=0, el=36)
def brown_rice():
    sh = [bean(.78 * a, .3, .26, b, 0, 2.4) for a, b in ((1, .1), (.9, .18), (1.05, -.05))]
    def col(p, u, v): c = mix("#a87a45", "#d6ac72", noise(p, 3, 3) * .6 + .5); return mix(c, "#f0dfbd", step(.2, .6, noise(p, 2.2, 3, seed=5)) * .7)
    return filled(kinds("brown_rice", sh, col, .42, .08, .1, 7, 7, (128, 64), sss=.1), 1200, "white", 5.4, 4.4, color="#8a6537", spill=9, tint=.14)


@food("quinoa", az=0, el=40)
def quinoa():
    def grain(s, k):
        def g(u, v): x, y, z = bean(.27 * s, .27 * s, .18 * s, 0, 0, 2)(u, v); ring = np.exp(-((np.hypot(x, y) / (.27 * s / 2) - .86) / .2) ** 2) * .018; return x, y, z * (1 + 0 * ring) + np.sign(z) * ring
        return g
    def col(p, u, v): d = np.hypot(p[..., 0], p[..., 1]) / .135; c = mix("#d2b67e", "#eadbb2", noise(p, 8, 3) * .6 + .5); return mix(c, "#fbf6e8", np.exp(-((d - .9) / .14) ** 2) * .9)
    return filled(kinds("quinoa", [grain(1, 0), grain(.9, 1), grain(1.08, 2)], col, .42, .05, .1, 10, 7, (128, 64), sss=.15), 1350, "dark", 3.9, 3.1, color="#9c8350", spill=26, tint=.1, top=2.7, edge=2.2, ball=True, drop=-300, damp=.3)


@food("millet", az=0, el=40)
def millet():
    sh = [bean(.255 * a, .25 * a, .23 * a, 0, 0, 2.05) for a in (1, .9, 1.06)]
    def col(p, u, v): c = mix("#d9b044", "#f2d98a", noise(p, 7, 3) * .6 + .5); return mix(c, "#8f6a2a", step(.1, .0, np.asarray(v)) * .8)
    return filled(kinds("millet", sh, col, .4, .05, .1, 8, 6, (128, 64), sss=.1), 1450, "white", 3.9, 3.1, color="#a98631", spill=30, tint=.12, top=2.7, edge=2.2, ball=True, drop=-300, damp=.3)


@food("sorghum", az=0, el=40)
def sorghum():
    sh = [bean(.43 * a, .41 * a, .36 * a, 0, 0, 2.1, rough=.03) for a in (1, .9, 1.06)]
    def col(p, u, v): c = mix("#a9673f", "#dcb088", noise(p, 4, 3) * .7 + .5); c = mix(c, "#7c3f26", step(.2, .7, noise(p, 3, 3, seed=3)) * .5); return mix(c, "#2a1712", step(.14, .05, np.asarray(v)) * .9)
    return filled(kinds("sorghum", sh, col, .45, .08, .08, 9, 7, (128, 64)), 820, "white", 5, 4, color="#6f3f28", spill=18, tint=.2, ball=True, drop=-400, damp=.25)


@food("oats", az=0, el=38)
def oats():
    def flake(s, k):
        def g(u, v):
            x, y, z = bean(.92 * s, .66 * s, .09, 0, 0, 2.1)(u, v); p = np.stack([x, y, z * 0], -1); e = 1 + .12 * noise(p, 3.2, 3, seed=k); x, y = x * e, y * e; return x, y, z + .09 * (x ** 2 * (1 if k % 2 else -1) + y ** 2 * .8) * 2 + .03 * noise(p, 3, 2, seed=k + 4) - .03 * np.exp(-(y / .05) ** 2) * np.sign(z)
        return g
    def col(p, u, v): c = mix("#cfae78", "#f1e1bf", noise(p, 2.6, 4) * .7 + .55); c = mix(c, "#b58d55", step(.25, .8, noise(p, 7, 3, seed=2)) * .5); return mix(c, "#9d7643", np.exp(-(p[..., 1] / .028) ** 2) * .55)
    return filled(kinds("oat", [flake(1, 1), flake(.88, 2), flake(1.1, 3), flake(.95, 4)], col, .8, .2, 0, 11, 6, (256, 128)), 620, "green", 6.4, 5.2, color="#9a7d4e", spill=9, tint=.1)


# ------------------------------------------------------------ leaves from photos of real leaves
def leaves(pic, grade, size=1024):
    """Finds every leaf on a photo sheet and returns (material, [outline of each leaf])."""
    from scipy import ndimage
    d = f"{SRC}/acg/{pic}/{pic}_2K-JPG_"; used[pic] = dict(name=pic, by="ambientCG", licence="CC0", url=f"https://ambientcg.com/view?id={pic}"); op = pixels(bpy.data.images.load(d + "Opacity.jpg"))[::4, ::4, 0] > .5; col = bpy.data.images.load(d + "Color.jpg")
    im = shrink(col, size, grade); nm = shrink(bpy.data.images.load(d + "NormalGL.jpg"), size); m = material(pic, img=im, rough=.42, normal=nm, bump=0, coat=.12, tint=True); L, n = ndimage.label(op); out = []
    for s in ndimage.find_objects(L):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h * w > 2500: out.append((s[0].start, s[1].start, op[s]))
    return m, out, op.shape


def leaf(m, item, shape, L=7., rows=14, cols=7, bend=.5, fold=.25, wave=.12, seed=0, side=False):
    """One leaf that follows the outline of the photographed one; bends like a fresh leaf."""
    r0, c0, a = item; a = a.T[:, :] if side else a; h, w = a.shape; P, UV = [], []; ys = np.linspace(.01, .985, rows)
    for y in ys:
        x = np.flatnonzero(a[min(h - 1, int(y * h))]); x0, x1 = (x[0], x[-1] + 1) if len(x) else (w / 2 - 1, w / 2 + 1); q = np.linspace(x0, x1, cols); P.append([((k - w / 2) / h, y) for k in q]); UV.append([(k, y * h) for k in q])
    P = np.array(P) * L; UV = np.array(UV); x, y = P[..., 0], P[..., 1]; half = np.maximum(np.abs(x).max(1, keepdims=True), 1e-3); rel = x / half; ang = bend * (y / L) ** 1.3; yy = np.cumsum(np.r_[np.zeros((1, cols)), np.diff(y, axis=0) * np.cos(ang[1:])], 0); zz = np.cumsum(np.r_[np.zeros((1, cols)), np.diff(y, axis=0) * np.sin(ang[1:])], 0)
    z = -zz + fold * np.abs(x) + wave * np.sin(y * 2.1 + seed) * rel ** 2 * np.minimum(half, 1.) + wave * .6 * noise(np.stack([x, y, x * 0 + seed], -1), .7, 2) * np.abs(rel); G = np.stack([x, yy, z], -1)
    o = grid("leaf", G, False, [m]); me = o.data; n = rows * cols; uv = np.stack([(c0 + (UV[..., 1] if side else UV[..., 0])) / shape[1], (r0 + (UV[..., 0] if side else UV[..., 1])) / shape[0]], -1).reshape(-1, 2)
    from scipy.spatial import cKDTree
    idx = cKDTree(G.reshape(-1, 3)).query(points(o))[1]; lv = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", lv); me.uv_layers[0].data.foreach_set("uv", uv[idx][lv].astype("f4").ravel())
    t = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); k = random.uniform(.82, 1.1); t.data.foreach_set("color", np.tile(np.array([k * random.uniform(.94, 1.04), k, k * .97, 1], "f4"), len(me.vertices))); return o


def heap(pic, grade, n=46, R=7., H=4.6, L=(5.5, 8), seed=3, side=False, tilt=34, crumple=0., **kw):
    """A loose heap of fresh leaves."""
    random.seed(seed); m, items, shape = leaves(pic, grade); out = []
    for i in range(n):
        q = math.sqrt((i + .5) / n); a = i * 2.39996 + random.uniform(-.3, .3); r = q * R * .78; o = leaf(m, items[i % len(items)], shape, random.uniform(*L), bend=random.uniform(.25, 1.1) + crumple, fold=random.uniform(.12, .42) + crumple * .5, wave=random.uniform(.08, .22) + crumple * .6, seed=i, side=side, **kw)
        z = H * (1 - q ** 1.9) * .92 + .15; slope = q * tilt + random.uniform(-10, 10); yaw = math.degrees(a) - 90 + random.uniform(-55, 55); M = Matrix.Translation(V((math.cos(a) * r, math.sin(a) * r, z))) @ Euler((0, 0, rad(yaw))).to_matrix().to_4x4() @ Euler((rad(-slope), rad(random.uniform(-16, 16)), 0)).to_matrix().to_4x4() @ Matrix.Translation(V((0, -3.2, 0)))
        o.data.transform(M); p = points(o); p[:, 2] = np.maximum(p[:, 2], .02 + .004 * (i % 9)); set_points(o, p); out.append(smooth(o))
    return out


def stem(pts, r=.16, color="#9dbb6a", r2=None, seg=7):
    c = curve(pts, 10); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; up = np.array([0, 0, 1.]); a = np.arange(seg) / seg * 2 * np.pi; R = np.linspace(r, r2 or r * .7, 10); P = []
    for q, d, k in zip(c, t, R): s = np.cross(d, up); s /= max(np.linalg.norm(s), 1e-6); b = np.cross(s, d); P.append(q + k * (np.cos(a)[:, None] * s + np.sin(a)[:, None] * b))
    return grid("stem", np.array(P), True, [bpy.data.materials.get("stem") or material("stem", color, rough=.45, coat=.1, tint=False)])


@food("spinach", az=0, el=34)
def spinach(): return heap("LeafSet004", lambda c: levels(1.02, 1.12, .92)(c) * np.array((.62, .82, .5)), 54, 7.4, 5.2, (5.2, 7.6))


@food("amaranth_fresh", az=0, el=34)
def amaranth_fresh(): return heap("LeafSet018", lambda c: levels(1, .92, 1.05)(c) * np.array((.62, .86, .5)), 50, 7.4, 5., (5, 7.4))


# ------------------------------------------------------------ okra and cassava
def pod(L=9., r=.95, k=0, cut=None):
    def g(u, v):
        v = np.asarray(v, "f8"); a = 2 * np.pi * np.asarray(u); t = v; prof = np.interp(t, [0, .015, .05, .09, .13, .3, .6, .85, .97, 1], [.12, .2, .24, .72, .96, 1, .78, .36, .1, .02]) * r; ridge = 1 + .085 * np.cos(5 * a) * step(.06, .16, t) * step(1, .85, t) + .015 * np.cos(10 * a); x = (t - .5) * L; b = .35 * np.sin(t * 3 + k) * L / 9
        return x, prof * ridge * np.cos(a) + b, prof * ridge * np.sin(a)
    return g


@food("okra", az=0, el=34)
def okra():
    def col(p, u, v):
        a = np.asarray(u) * 2 * np.pi; v = np.asarray(v); c = mix("#55762a", "#8fae50", noise(p * np.array([.5, 2, 2]), 1.2, 4) * .5 + .5); c = mix(c, "#b2c775", step(.55, 1, np.cos(5 * a)) * .5); c = mix(c, "#7c8d3d", step(.11, .07, v)); return mix(c * (1 + .06 * noise(p, 14, 2))[..., None], "#5c4a2c", step(.02, 0, v))
    f = [pod(9.4, .98, 0), pod(8.2, .92, 1), pod(10.2, 1.02, 2)]; m = material("okra", img=image("okra", paint(f[0], col, 512, 512)), rough=.5, bump=.25, coat=.05); o = [surf("okra", x, 30, 26, m) for x in f]
    def face(p): x, y = p[..., 0], p[..., 1]; a = np.arctan2(y, x); r = np.hypot(x, y) / (.9 * (1 + .085 * np.cos(5 * a))); c = mix("#dfe8bd", "#c2d48c", step(.3, .95, r)); hole = np.exp(-((np.cos(a * 2.5) ** 2) / .5) ** 2) * step(.2, .32, r) * step(.78, .66, r); c = mix(c, "#93ab52", hole * .85); c = mix(c, "#fbf7e6", step(.19, .14, np.minimum.reduce([np.hypot(x - .9 * .5 * np.cos(q), y - .9 * .5 * np.sin(q)) for q in np.arange(5) * 2 * np.pi / 5 + np.pi / 5]))); return mix(c, "#5f8030", step(.9, .99, r))
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; fm = material("okra_cut", img=image("okra_cut", face(np.stack([x, y], -1))), rough=.35, coat=.2); cuts = []
    for X, Y, R in ((6.2, -4.6, (0, 0, 0)), (3.9, -5.6, (0, 22, 40)), (8, -3.2, (90, 0, 50))):
        a = np.arange(40) / 40 * 2 * np.pi; rim = .9 * (1 + .085 * np.cos(5 * a)); P = np.stack([np.stack([q * rim * np.cos(a), q * rim * np.sin(a), np.full(40, z)], -1) for q, z in ((0, .35), (.6, .35), (.97, .35), (1, .3), (1, -.3), (.97, -.35), (0, -.35))]); c = grid("cut", P, True, [fm]); co = points(c)
        for l in c.data.loops: q = co[l.vertex_index]; c.data.uv_layers[0].data[l.index].uv = ((q[0] + 1) / 2, (q[1] + 1) / 2)
        cuts.append(place(c, X, Y, 0, R))
    it = [place(copy(o[i % 3]), x=x, y=y, z=z, rot=(i * 50, 0, r)) for i, (x, y, z, r) in enumerate(((-1, -3.2, .2, 8), (.5, -.8, .2, -6), (-.6, 1.6, .2, 12), (1, 4, .2, 2), (0, -1.8, 3, 24), (.4, 1.4, 3.2, -14), (-.4, 0, 6, 40)))]
    away(o); return settle(it, friction=.9, damp=.5) + cuts


@food("cassava", az=0, el=28)
def cassava():
    def root(L, r, k):
        def g(u, v):
            v = np.asarray(v, "f8"); a = 2 * np.pi * np.asarray(u); prof = np.interp(v, [0, .02, .07, .18, .4, .7, .9, .98, 1], [0, .42, .66, .92, 1, .86, .55, .25, 0]) * r; x = (v - .5) * L; q = np.stack([x, prof * np.cos(a), prof * np.sin(a)], -1); d = 1 + .07 * noise(q, .28, 3, seed=k) + .018 * np.sin(x * 2.2 + 1.5 * noise(q, .3, 2, seed=k + 3)); b = .07 * L * np.sin(v * 3.1 + k); return x, prof * d * np.cos(a) + b, prof * d * np.sin(a)
        return g
    def bark(p, u, v): q = p * np.array([1.6, .8, .8]); c = mix("#4b3020", "#87603f", noise(q, 1.1, 5) * .8 + .5); c = mix(c, "#b48a62", step(.3, .75, noise(p * np.array([2.5, .6, .6]), .9, 4, seed=3)) * .6); return mix(c, "#2e1c12", np.exp(-(np.sin(p[..., 0] * 2.2 + 1.5 * noise(p, .3, 2)) - 1) ** 2 / .02) * .5)
    f = [root(24, 2.9, 0), root(21, 2.6, 2)]; m = material("bark", img=image("bark", paint(f[0], bark, 1024, 1024)), rough=.85, bump=.8, tint=False); o = [surf("root", x, 36, 44, m) for x in f]
    y, x = np.mgrid[-1:1:512j, -1:1:512j]; r = np.hypot(x, y); pp = np.stack([x, y, x * 0], -1); a = np.arctan2(y, x); c = mix("#f6f1e2", "#fffdf6", noise(pp, 3, 4) * .5 + .5); c = mix(c, "#e4d9bd", step(.3, .9, noise(np.stack([np.cos(a) * 3, np.sin(a) * 3, r], -1), 2.5, 3)) * .35); c = mix(c, "#cbb78f", step(.045, .02, r)); c = mix(c, "#e9c9bb", step(.86, .9, r)); c = mix(c, "#5a3a26", step(.955, .985, r)); cm = material("flesh", img=image("flesh", c), rough=.55, bump=.15, tint=False)
    def piece(L_, R_, k):
        s = surf("side", lambda u, v: (lambda b: ((np.asarray(v) - .5) * L_, R_ * b * np.cos(2 * np.pi * np.asarray(u)), R_ * b * np.sin(2 * np.pi * np.asarray(u))))(1 + .05 * noise(np.stack([np.cos(2 * np.pi * np.asarray(u)) * 1.4, np.sin(2 * np.pi * np.asarray(u)) * 1.4, np.asarray(v) * 1.2], -1), 1, 2, seed=k)), 40, 8, m); caps = []
        q = points(s)
        for e in (-1, 1): ring = np.array(sorted([t for t in q.tolist() if abs(t[0] - e * L_ / 2) < 1e-3], key=lambda t: math.atan2(t[2], t[1]))); mid = np.array([e * L_ / 2, 0, 0]); P = np.stack([mid + (ring - mid) * z for z in (0, .5, .97, 1)]); cp = grid("cap", P, True, [cm]); co = points(cp); [setattr(cp.data.uv_layers[0].data[l.index], "uv", (.5 + co[l.vertex_index][1] / R_ / 2.1, .5 + co[l.vertex_index][2] / R_ / 2.1)) for l in cp.data.loops]; caps.append(cp)
        return join([s] + caps, "piece")
    it = [place(o[0], -2, -1, .3, (0, 0, 14)), place(o[1], 1, 5.4, .3, (0, 0, -8))]; return settle(it, friction=.9, damp=.6) + [place(piece(5.5, 2.7, 1), 9.6, -5.4, 0, (0, 0, -116)), place(piece(3, 2.5, 5), 3.4, -7.4, 0, (0, 88, 20))]
