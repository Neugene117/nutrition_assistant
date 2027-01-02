"""Drinks, dairy, meat dishes, flour and sweets that had to be modelled."""
from kit import *
from tableware import *
from grown import bean, kinds, filled, pour, base, away, wood_turned, soybeans, stem, leaf, leaves


# ------------------------------------------------------------ bottles, jars and what is in them
def bottle(outer, t=.26, seg=64, mat=None):
    """Glass vessel from its outer line (bottom centre to lip).  Returns (glass, inner line)."""
    o = curve(outer, 44); i = o.copy(); i[:, 0] = np.maximum(o[:, 0] - t, 0); i = i[o[:, 1] > t * 1.6]; i = np.r_[[(0, t * 2.2), (i[0, 0] * .7, t * 2.2)], i]; return lathe("glass", np.r_[i, o[::-1]], seg, mat or clear()), i


def inside(line, top, mat, seg=64, gap=.012, dip=.05):
    """The liquid that fills a vessel up to a height."""
    z = np.linspace(line[0, 1], top, 26); p = [(0, z[0] + .01)] + [(max(np.interp(q, line[1:, 1], line[1:, 0]) - gap, .01), q + .01) for q in z]; r = p[-1][0]; return lathe("liquid", p + [(r * .96, top - dip), (r * .6, top - dip * 1.3), (0, top - dip * 1.3)], seg, mat)


def drink(r, h, top, mat, taper=.86, x=0, y=0):
    g = tumbler(r, h, taper=taper); l = liquid(r, h, .8, top, mat, taper)
    for o in (g, l): o.data.transform(Matrix.Translation(V((x, y, 0))))
    return g, l


MILK = [(0, .35), (2.5, .12), (3.3, 0), (3.78, .5), (3.86, 1.6), (3.86, 10.6), (3.6, 12.8), (2.6, 15.6), (1.9, 17.6), (1.78, 19.6), (1.98, 20.2), (2.06, 20.8), (1.9, 21.1)]


@food("milk", az=0, el=14, exposure=.28)
def milk():
    m = material("milk", "#fbf9f3", rough=.22, sss=.25, coat=.2); b, i = bottle(MILK); l = inside(i, 15.2, m); [o.data.transform(Matrix.Translation(V((-3.4, 2.4, 0)))) for o in (b, l)]; g, d = drink(3.5, 10.6, 8.9, m, x=4.2, y=-2.2); return [l, d], [b, g]


@food("soy_milk", az=0, el=24)
def soy_milk():
    m = material("soy_milk", "#efe2c6", rough=.24, sss=.25, coat=.2); g, d = drink(3.5, 10.6, 9, m, x=-3.4, y=1.6); r = soybeans(); dx, dy, k = 5., -2.4, .62; return [d] + [move(o, dx, dy, k) for o in r], g


def move(o, x, y, k): bake_transform(o); o.data.transform(Matrix.Translation(V((x, y, 0))) @ Matrix.Scale(k, 4)); return o


def swirl(top, r, turns=2.6, h=.28, peak=.6):
    def f(p): q = np.hypot(p[..., 0], p[..., 1]) / r; a = np.arctan2(p[..., 1], p[..., 0]); w = np.sin(a - q * turns * 2 * np.pi) * .5 + .5; return top + h * (w ** 1.5 - .4) * step(0, .25, q) * step(1, .72, q) + peak * np.exp(-(q / .2) ** 2) - .25 * step(.8, 1, q) + .05 * noise(p, .5, 2)
    return f


@food("yogurt", az=0, el=34)
def yogurt(): y = disc("yogurt", swirl(3.9, 5.85, 2.2, .42, .8), 5.95, lambda p: mix("#f6f1e6", "#fffefb", noise(p, .5, 3) * .5 + .6), 256, 44, 120, rough=.25, sss=.2, coat=.25); return [bowl("green", 6.6, 5.2), y, place(scan("ph:wooden_spoon", 17, 4000, 1024, rough=.5, bump=.3, grade=levels(1.25, 1.15, 1.1)), 10.6, -1.5, 0, (0, 0, 84))]


@food("peanut_butter", az=0, el=32)
def peanut_butter():
    col = lambda p: mix(mix("#9a6230", "#c98f52", noise(p, .9, 4) * .6 + .5), "#7a4920", step(.35, .8, noise(p, 5, 2)) * .5); d = disc("pb", swirl(3.1, 4.4, 1.9, .5, 1.), 4.45, col, 512, 40, 110, rough=.3, coat=.3, bump=.15); g = lambda c: np.clip(levels(1.16, 1.12, .92)(c) * np.array((1.07, .97, .87)), 0, 1)
    nuts = [scan(f"peanut_{n}", s, 1500, 512, rough=.75, bump=.7, grade=g) for n, s in (("005", 3.9), ("019", 3.7), ("027", 4))]; return [bowl("dark", 5, 4.2), d] + [place(o, x, y, 0, (r, 8, r * 2)) for o, x, y, r in zip(nuts, (7.3, 6.6, 9.6), (-3.4, 1.2, -.6), (20, 95, 200))]


# ------------------------------------------------------------ meat
def slab(R, H, out, p=3., lump=None):
    """Flat piece with a round edge; out(angle) shapes its outline."""
    def g(u, v): th = np.pi * np.asarray(v, "f8"); a = 2 * np.pi * np.asarray(u); c, s = np.cos(th), np.sin(th); r = np.abs(s) ** (2 / p) * R * out(a); z = -np.sign(c) * np.abs(c) ** (2 / (p * .62)) * H / 2; q = np.stack([r * np.cos(a), r * np.sin(a), z], -1); return tuple(np.moveaxis(q if lump is None else q + lump(q, a, v), -1, 0))
    return g


@food("beef", az=0, el=32)
def beef():
    """Minced meat: many small lumps pressed together, browned on the grill."""
    def lump(s): return lambda q, a, v: np.stack([np.cos(a), np.sin(a), np.sign(q[..., 2]) * .9], -1) * (.2 * (.5 - cells(q, 1.25, s)) + .12 * (.5 - cells(q, 2.6, s + 3)) + .09 * noise(q, .8, 3, seed=s))[..., None]
    def col(p, u, v):
        c = mix("#5b3524", "#9a6a49", noise(p, 1.3, 5) * .8 + .5); c = mix(c, "#b98a66", step(.3, .8, noise(p, 3.1, 4, seed=4)) * .5); c = mix(c, "#2b1710", step(.5, .85, cells(p, 1.25, 1)) * .75); c = mix(c, "#3a2016", step(.45, .8, cells(p, 2.6, 4)) * .45)
        bar = step(.8, .98, np.cos(p[..., 1] * 2 * np.pi / 2.3 + .5 * noise(p, .5, 2))) * step(-.25, .3, noise(p, 1.4, 3, seed=5) + .28) * (p[..., 2] > .15); return mix(c, "#190d09", bar * .88)
    out = []
    for i, (x, y, r) in enumerate(((-2.7, 1.9, (0, 0, 20)), (2.8, -2, (0, 13, -26)))): f = slab(5.2, 1.9, lambda a, i=i: 1 + .035 * np.sin(a * 2 + i) + .025 * np.sin(a * 5 + i * 2) + .012 * np.sin(a * 11 + i), 3.1, lump(i + 1)); out.append((surf("patty", f, 110, 60, material(f"patty{i}", img=image(f"patty{i}", paint(f, col, 1024, 512)), rough=.58, bump=.7, coat=.08)), x, y, r))
    b = plate("dark", 11.5); a = rest(out[0][0], b, *out[0][1:3], out[0][3], -.12); c = place(out[1][0], 2.8, -2.1, .95, (0, 15, -26)); return [b, a, c] + herbs(b, [(-7.4, -4.2, 20), (-6.5, -5.5, 60), (-7.9, -5.4, 110)])


def herbs(b, at, pic="LeafSet018"):
    m, items, shape = leaves(pic, lambda c: levels(1, .95, 1.05)(c) * np.array((.6, .9, .45)), 512); return [rest(leaf(m, items[i % len(items)], shape, 2.6, 9, 5, .5, .3, .08, i), b, x, y, (0, 0, r), .03) for i, (x, y, r) in enumerate(at)]


@food("beef_liver", az=0, el=38)
def beef_liver():
    """Three thin slices of liver, browned in the pan."""
    def col(s): return lambda p, u, v: (lambda c: mix(mix(c, "#2a130d", step(.05, .6, noise(p, .7, 5, seed=s + 4)) * .7), "#b07e5c", step(.45, .9, noise(p, 2.4, 4, seed=s)) * .4))(mix(mix("#6b3a29", "#93603f", noise(p, .5, 5, seed=s) * .8 + .5), "#4a2519", step(.5, .75, cells(p, 1.9, s)) * .5))
    b = plate("white", 11.5); out = [b]
    for i, (x, y, z, r) in enumerate(((-3.3, 2.1, .6, (0, 3, 24)), (3.1, 2.3, .72, (0, -7, -32)), (.1, -2.3, 1.2, (-8, 4, 6)))):
        edge = lambda a, i=i: 1 + .15 * np.sin(a * 2 + i * 1.7) + .08 * np.sin(a * 3 + i * 2.9) + .035 * np.sin(a * 7 + i) + .02 * np.sin(a * 13 + i * 2)
        f = slab(4.3, .85, edge, 2.7, lambda q, a, v, i=i: np.stack([q[..., 0] * .24, q[..., 1] * -.14, .3 * noise(q, .33, 3, seed=i + 2) + .07 * noise(q, 1.3, 3, seed=i) + .03 * (.5 - cells(q, 2.4, i))], -1)); out.append(place(surf("liver", f, 96, 40, material(f"liver{i}", img=image(f"liver{i}", paint(f, col(i), 1024, 512)), rough=.46, bump=.55, coat=.12)), x, y, z, r))
    return out + herbs(b, [(-6.6, -4.9, 20), (-5.6, -6, 70), (7.4, -3.6, 200)])


# ------------------------------------------------------------ flour, sugar, chocolate
@food("maize_flour", az=0, el=32)
def maize_flour():
    f = lambda p: 4.1 + 1.9 * np.clip(1 - np.hypot(p[..., 0], p[..., 1] * 1.05) / 6.2, 0, 1) ** 1.25 + .22 * noise(p, .55, 4) + .07 * noise(p, 2.2, 3) - .5 * np.exp(-(((p[..., 0] - 1.8) ** 2 + (p[..., 1] + 1.9) ** 2) / 1.3)) - .25 * step(.86, 1, np.hypot(p[..., 0], p[..., 1]) / 6.3)
    d = disc("flour", f, 6.35, lambda p: mix("#eadca9", "#fbf3d4", noise(p, 1.5, 5) * .6 + .6), 512, 52, 120, normal=lambda p: noise(p, 4, 4) * .6 + cells(p, 9) * .5, rough=.95); g = levels(1.02, 1.02, .82)
    return [wood_turned(7.2, 5.4), d, place(scan("corn_025", 17, 9000, rough=.42, bump=.35, coat=.05, grade=g), 2.5, -9.6, 0, (90, 0, 82))]


@food("sugar", az=0, el=30, exposure=-.22)
def sugar():
    cr = lambda p: cells(p, 7) * 1.1 + cells(p, 13, 3) * .6; col = lambda p: mix("#e9e7e0", "#ffffff", np.clip(cells(p, 7) * 1.1, 0, 1)); f = lambda p: 3.05 + 1.25 * np.clip(1 - np.hypot(p[..., 0], p[..., 1]) / 4.3, 0, 1) ** 1.2 + .07 * noise(p, 1.2, 3) + .03 * noise(p, 5, 2); d = disc("sugar", f, 4.2, col, 512, 44, 100, normal=cr, rough=.5); b = [bowl("dark", 4.7, 3.9), d]
    yy, xx = np.mgrid[0:1:256j, 0:1:256j] * 1.9; pp = np.stack([xx, yy, xx * 0], -1); m = material("cube", img=image("cube", col(pp)), normal=image("cube_n", normal_map(cr(pp))), rough=.5, sss=.15); cubes = []
    for i, (x, y, z) in enumerate(((6.9, -2.6, .2), (8.9, -1.8, .2), (7.6, -.1, .2), (5.6, -4.8, .2), (8, -2, 2.6), (10.8, -3.6, .2))):
        bpy.ops.mesh.primitive_cube_add(size=1.75); o = bpy.context.object; only(o); q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = .09, 2; bpy.ops.object.modifier_apply(modifier="b"); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.subdivide(number_cuts=3); bpy.ops.uv.cube_project(cube_size=1.9, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT"); p = points(o); set_points(o, p * (1 + .012 * noise(p, 2.2, 2, seed=i))[:, None]); o.data.materials.clear(); o.data.materials.append(m); smooth(o, 40); cubes.append(place(o, x, y, z, (0, 0, i * 37)))
    return b + settle(cubes, friction=.9, damp=.4)


def choc(nx, ny, m, sx=2.35, sy=1.75, h=.92, seed=0):
    """A chocolate bar with nx by ny pieces."""
    e = [0, .035, .09, .17, .5, .83, .91, .965]; u = np.array([i + q for i in range(nx) for q in e] + [nx]); w = np.array([i + q for i in range(ny) for q in e] + [ny]); prof = lambda t: np.interp(t % 1, [0, .035, .09, .17, .83, .91, .965, 1], [0, .06, .72, 1, 1, .72, .06, 0]); X, Y = np.meshgrid(u, w); z = h * (.52 + .48 * np.minimum(prof(X), prof(Y))) - .05 * np.exp(-(((X % 1 - .5) / .3) ** 2 + ((Y % 1 - .5) / .3) ** 2)) * (prof(X) * prof(Y) > .9)
    P = np.stack([X * sx, Y * sy, z], -1); P = np.pad(P, ((1, 1), (1, 1), (0, 0)), "edge"); P[0, :, 2] = P[-1, :, 2] = P[:, 0, 2] = P[:, -1, 2] = 0; j = noise(np.stack([X * sx, Y * sy, X * 0 + seed], -1), 1.5, 3) * .05; P[1:-1, 1:-1, 2] += j * .3; o = grid("choc", P, False, [m]); return smooth(o, 32)


@food("dark_chocolate", az=0, el=36)
def dark_chocolate():
    yy, xx = np.mgrid[0:6:256j, 0:6:256j]; p = np.stack([xx, yy, xx * 0], -1); m = material("chocolate", img=image("chocolate", mix("#24120b", "#3a1e12", noise(p, .9, 5) * .7 + .5)), rough=.44, coat=.1, bump=.1); out = [place(choc(5, 4, m), -.6, 1.2, 0, (0, 0, 14)), place(choc(2, 2, m, seed=3), 1.6, .4, .95, (4, 3, -18)), place(choc(2, 1, m, seed=5), 5.2, -5.6, 0, (0, 0, -24)), place(choc(1, 1, m, seed=6), -4.4, -5.9, 0, (0, 0, 40))]
    for i, (x, y, r) in enumerate(((2, -6.4, .5), (.6, -5.5, .32), (7.9, -4.4, .36), (-2.1, -6.6, .28), (-6.3, -5, .24), (3.3, -4.9, .22))): f = bean(r * 2.2, r * 1.5, r * .9, 0, 0, 3.4, rough=.5, seed=i); out.append(place(surf("crumb", f, 8, 6, m), x, y, 0, (i * 30, 0, i * 70)))
    return out


# ------------------------------------------------------------ oil, honey, cola
@food("olive_oil", az=0, el=16)
def olive_oil():
    oil = material("oil", "#b79a1c", rough=.05, ior=1.47, glass=True, lit=.35); b, i = bottle([(0, .5), (2.4, .2), (2.95, 0), (3.2, .35), (3.25, 1.4), (3.25, 11.2), (3.05, 13), (1.9, 15.4), (1.28, 17.2), (1.2, 21.2), (1.42, 21.4), (1.46, 22), (1.3, 22.2)], .24); l = inside(i, 16.4, oil); im = lambda p, u, v: mix("#b58a5c", "#d9b98d", noise(p * np.array([1, 1, 2.]), 3.5, 4) * .8 + .5)
    cf = lambda u, v: (np.interp(v, [0, .04, .5, .96, 1], [0, .88, .98, 1.06, 0]) * np.cos(2 * np.pi * np.asarray(u)), np.interp(v, [0, .04, .5, .96, 1], [0, .88, .98, 1.06, 0]) * np.sin(2 * np.pi * np.asarray(u)), np.interp(v, [0, .04, .5, .96, 1], [0, .02, 1.3, 2.55, 2.6])); cork = surf("cork", cf, 24, 12, material("cork", img=image("cork", paint(cf, im)), rough=.85, bump=.4)); cork.data.transform(Matrix.Translation(V((0, 0, 20.5)))); [o.data.transform(Matrix.Translation(V((-2.6, 1.8, 0)))) for o in (b, l, cork)]
    dish = turned("dish", [(0, .5), (2.4, .55), (3.5, 1.), (3.85, 1.5)], [(3.98, 1.58), (4.1, 1.45), (3.5, .5), (2.4, .2), (2.3, 0), (0, .1)], "white", 64); pool = lathe("pool", [(0, .98), (3.2, .98), (3.42, 1.03)], 56, material("pool", "#c8ab24", rough=.2, coat=.12, lit=.3)); [o.data.transform(Matrix.Translation(V((5.2, -2.6, 0)))) for o in (dish, pool)]
    ol = lambda s, k: bean(2.3 * s, 1.55 * s, 1.5 * s, 0, 0, 2.05, rough=.02, seed=k); col = lambda p, u, v: mix(mix("#5d6b23", "#96a041", noise(p, 1.1, 4) * .6 + .5), "#4a3a22", step(.06, .02, np.asarray(v))); m = material("olive", img=image("olive", paint(ol(1, 0), col)), rough=.28, coat=.35)
    return [dish, pool, cork] + [place(surf("olive", ol(s, k), 20, 14, m), x, y, 0, (k * 40, 0, r)) for k, (s, x, y, r) in enumerate(((1, -.6, -5.2, 30), (.92, 1.4, -6.3, 110), (.96, 9.6, -5.8, 60)))], [b, l]


@food("honey", az=0, el=20)
def honey():
    h = material("honey", "#d4860f", rough=.06, ior=1.48, glass=True, lit=.45); b, i = bottle([(0, .45), (3, .15), (3.9, 0), (4.35, .5), (4.45, 1.5), (4.45, 7), (4.1, 8.2), (3.55, 8.7), (3.5, 9.1), (3.62, 9.3), (3.55, 9.7), (3.4, 9.8)], .26); l = inside(i, 8.3, h); dip = place(scan("dipper_a", 15.5, 9000, 1024, rough=.4, bump=.2, coat=.2)); dip.data.transform(Matrix.Rotation(rad(180), 4, "X")); dip = place(dip, 0, 0, 0, (-58, 0, -38)); dip.data.transform(Matrix.Translation(V((6.8, -5.2, 0))))
    drop = lathe("drop", [(0, .24), (1.1, .2), (1.75, .07), (1.9, 0)], 40, material("honey_drop", "#d98f1a", rough=.05, coat=.6, lit=.45), .08); drop.data.transform(Matrix.Translation(V((3.2, -8.6, 0)))); return [dip, drop], [b, l]


@food("cola", az=0, el=16)
def cola():
    c = material("cola", "#3a1206", rough=.04, ior=1.34, glass=True, lit=.12); g, l = drink(3.5, 13, 11.2, c, .8); ice = material("ice", (.97, .985, 1), rough=.08, ior=1.31, glass=True); cubes = []
    for i, (x, y, z, r) in enumerate(((-1.2, -.5, 11.1, (14, 22, 10)), (1.15, .35, 10.9, (-18, 10, 40)), (-.1, 1.5, 11.5, (30, -14, 70)), (.5, -1.6, 10.6, (8, -24, 25)))):
        bpy.ops.mesh.primitive_cube_add(size=1.9); o = bpy.context.object; only(o); q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = .2, 3; bpy.ops.object.modifier_apply(modifier="b"); p = points(o); set_points(o, p * (1 + .05 * noise(p, .7, 2, seed=i))[:, None]); o.data.materials.clear(); o.data.materials.append(ice); smooth(o, 50); o.data.transform(Matrix.Translation(V((x, y, z))) @ Euler([rad(t) for t in r]).to_matrix().to_4x4()); cubes.append(o)
    im = image("straw", mix("#f7f4ee", "#c3352b", step(.1, .0, np.abs(((np.mgrid[0:256, 0:64][0] / 256 * 9 + np.mgrid[0:256, 0:64][1] / 64) % 1) - .5) - .16))); s = stem([(-.9, .6, 1.2), (.5, .2, 8), (2.9, -.4, 17.6)], .34, r2=.34, seg=14); s.data.materials.clear(); s.data.materials.append(material("straw", img=im, rough=.6, tint=False))
    fz = material("fizz", "#8a5a34", rough=.2, coat=.4); fizz = []
    for i in range(46): a = random.uniform(0, 6.28); q = random.choice((.93, .9, .96)) * 3.18; fizz.append(place(surf("b", bean(.2, .2, .16), 7, 5, fz), math.cos(a) * q, math.sin(a) * q, 11.16, scale=random.uniform(.5, 1.2)))
    return [s] + fizz, [g, l] + cubes


# ------------------------------------------------------------ tinned tuna
def tin(r=4.2, h=3.5):
    """An open steel tin with rolled rims and beads round the side."""
    z = np.linspace(h - .34, .34, 30); q = (z - .34) / (h - .68); side = r + .045 * np.sin(q * 8 * np.pi) * step(.5, .36, np.abs(q - .5))
    p = np.r_[[(0, .2), (r - .5, .2), (r - .14, .28), (r - .1, .5), (r - .1, h - .16), (r - .08, h - .02), (r - .02, h + .08), (r + .07, h + .1), (r + .14, h + .03), (r + .15, h - .09), (r + .07, h - .2)], np.stack([side, z], 1), [(r + .07, .2), (r + .14, .1), (r + .12, 0), (r + .02, 0), (r - .1, .08), (0, .1)]]
    return lathe("tin", p, 96, steel())


def steel(): return material("steel", "#c9cccd", rough=.27, metal=1, tint=False)


@food("tuna", az=-14, el=40)
def tuna():
    r, h = 4.2, 3.5; g = np.random.default_rng(8); S, tries = [], 0
    while len(S) < 30 and tries < 4000:
        q = g.uniform(-r, r, 2); tries += 1
        if np.hypot(*q) < r and all(np.hypot(*(q - o)) > .98 for o in S): S.append(q)
    S = np.array(S); th = g.uniform(0, np.pi, len(S)); tone, up = g.uniform(0, 1, len(S)), g.uniform(-.13, .16, len(S))

    def pressed(p):
        """Pieces of cooked fish side by side: (height, colour).  Every piece has its own direction of the fibres."""
        p = np.asarray(p, "f8"); q = p[..., :2] + .2 * np.stack([noise(p, 1.3, 3, seed=1), noise(p, 1.3, 3, seed=2)], -1); d = q[..., None, :] - S; c, s = np.cos(th), np.sin(th); along, side = d[..., 0] * c + d[..., 1] * s, -d[..., 0] * s + d[..., 1] * c
        m = np.hypot(along / 1.45, side); i = np.argsort(m, -1)[..., :2]; pick = lambda x, k: np.take_along_axis(x, i[..., k:k + 1], -1)[..., 0]; edge = pick(m, 1) - pick(m, 0); k = i[..., 0]; a, w = pick(along, 0), pick(side, 0)
        fib = noise(np.stack([a * .55 + k, w * 4.6, k * 3.1], -1), 1.5, 4); layer = np.abs(((w * 1.25 + .22 * noise(np.stack([a, w, k * 1.], -1), 1.1, 3) + k * .37) % 1) - .5) * 2; crack = step(.0, .2, edge); gap = step(.0, .16, layer)
        col = mix(mix("#d0ab92", "#e6cbb5", tone[k]), "#f6eade", np.clip(fib * .75 + .32, 0, 1)); col = mix(col, "#b08a73", (1 - gap) * .5); col = mix("#7d5c49", col, .25 + .75 * crack); return up[k] + .3 * crack + .07 * gap + .05 * fib, col
    far = lambda p: step(r - .1, r - .75, np.hypot(p[..., 0], p[..., 1]))
    fish = disc("tuna", lambda p: h - .78 + pressed(p)[0] * .85 * far(p) + .22 * far(p), r - .12, lambda p: pressed(p)[1], px=1024, nr=46, na=120, normal=lambda p: pressed(p)[0], rough=.4, coat=.3, sss=.12)
    def flake(L, W, H, k):  # a loose piece on top, torn at the ends, in thin layers
        def f(u, v):
            t_, a = np.pi * np.asarray(v, "f8"), 2 * np.pi * np.asarray(u); c, s = np.cos(t_), np.sin(t_); sq = lambda x, e: np.sign(x) * np.abs(x) ** e; t, w = -sq(c, .5), np.abs(s) ** .45; x, y, z = t * L / 2, w * sq(np.cos(a), .5) * W / 2, w * sq(np.sin(a), .5) * H / 2
            n = noise(np.stack([x * .7, y * 1.5, z * 1.5], -1), .9, 4, seed=k); m = 1 + .3 * n; return x * m + .3 * n, y * m, z * m + .05 * np.sin(y * 7 + n * 4) + .1 * np.cos(x * 1.3)
        return f
    def col(p, u, v): c = mix("#d3ae96", "#f4e6d9", np.clip(noise(p * np.array([.3, 4, 4]), 1.6, 4) * .9 + .5, 0, 1)); return mix(c, "#b08a73", step(.45, .8, noise(p * np.array([.25, 3, 5]), 1.4, 2, seed=5)) * .5)
    ks = kinds("flakes", [flake(2.5, 1.5, .55, 1), flake(2.1, 1.35, .5, 2), flake(1.7, 1.1, .5, 3)], col, .42, .3, .25, 26, 17, (384, 256), sss=.12); top = [rest(copy(ks[i % 3]), fish, x, y, (rx, ry, rz), .12) for i, (x, y, rx, ry, rz) in enumerate(((.5, .2, 8, -7, 24), (-1.5, .9, -9, 6, 112), (1.5, -1.5, 10, 9, 160), (-.9, -1.4, -6, -9, 64), (1.3, 1.9, 7, 8, 80)))]; away(ks)
    lid = lathe("lid", [(0, .09), (1.1, .09), (1.2, .14), (2.55, .14), (2.66, .07), (3.4, .07), (3.54, .15), (3.9, .15), (4, .07), (3.9, 0), (3.5, .01), (3.42, -.03), (2.6, -.03), (2.5, .04), (1.25, .04), (1.15, 0), (0, 0)], 84, steel()); pull = lathe("pull", [(.95 + .1 * np.cos(x), .1 * np.sin(x)) for x in np.linspace(0, 2 * np.pi, 10)], 40, steel()); pull.data.transform(Matrix.Translation((0, -2.3, .25)))
    for o in (lid, pull): p = points(o); p[:, 2] += .03 * (4 - p[:, 1]) ** 2; set_points(o, p); o.data.transform(Matrix.Translation((0, r - .05, h + .12)) @ Matrix.Rotation(rad(-112), 4, "X") @ Matrix.Translation((0, -4, 0)))
    return [tin(r, h), fish, *top, lid, pull]
