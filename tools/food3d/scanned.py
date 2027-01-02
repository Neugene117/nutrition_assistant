"""Foods that are real 3D scans: arranged, cleaned and made light enough for a web page."""
from kit import *
from tableware import *
from grown import base, bean, heap


@food("apple", az=8)
def apple(): return [place(scan("ph:food_apple_01", 7.8, 7000, rough=.3, bump=.15, coat=.3), 0, 0, 0, (0, 0, 30)), place(scan("apple_021", 7.4, 6000, rough=.34, bump=.2, coat=.25, grade=levels(1.05, 1.1, 1.12)), -6.6, 4.2, 0, (12, -8, 70))]


@food("carrot", az=10, el=34)
def carrot():
    a = [place(scan(f"carrot_{n}", s, 5000, rough=.5, bump=.35, grade=levels(1.12, 1.12, 1.15)), y * .3, y, z, (90, 0, 90 + r)) for n, s, y, z, r in (("001", 18, -3, 1, 8), ("003", 17, .6, 1.2, -6), ("005", 15.5, 4, 1, 4))]
    return settle(a + [place(copy(a[0]), x=.5, y=-.8, z=5, rot=(0, 20, 24))], friction=.9, damp=.5)


@food("tomato", az=-6)
def tomato(): return [place(scan("tomato_026", 7, 8000, rough=.28, bump=.1, coat=.35, grade=levels(1.1, 1.1, 1.12)), 0, -1, 0, (8, 0, 20)), place(scan("tomato_020", 7.4, 8000, rough=.28, bump=.1, coat=.35, grade=levels(1.1, 1.12, 1.1)), -6.4, 3.4, 0, (-6, 10, 120)), place(scan("tomato_019", 6.6, 7000, rough=.28, bump=.1, coat=.35, grade=levels(1.05, 1.1, 1.1)), 5, 5, 0, (10, 8, 200))]


@food("onion", az=5)
def onion(): return [place(scan("onion_015", 7.6, 8000, rough=.34, bump=.3, coat=.15, grade=levels(1.12, 1.15, 1.05)), 0, -.5, 0, (14, 8, 10)), place(scan("onion_024", 7, 8000, rough=.36, bump=.3, coat=.1, grade=levels(1.1, 1.15, 1.05)), -6.2, 4, 0, (4, -12, 80)), place(scan("ph:yellow_onion", 9, 7000, rough=.35, bump=.2, coat=.15), 5.2, 5, 0, (0, 14, 140))]


@food("lemon", az=10)
def lemon(): a = scan("ph:lemon", 8.4, 6000, rough=.36, bump=.25, coat=.2, grade=levels(1.14, 1.18, 1.08)); return settle([place(a, 0, -1, .3, (84, 0, 62)), place(copy(a), x=-5.6, y=4.5, z=.3, rot=(0, 20, 130))], friction=.9, damp=.5)


@food("orange", az=0, el=30)
def orange(): return [place(scan("orange_a", 7.8, 900, rough=.4, bump=.35, coat=.15, grade=levels(1, 1, 1)), 3.6, -2, 0, (-24, 8, 10)), place(scan("orange_014", 7.9, 7000, rough=.42, bump=.5, grade=levels(1.06, 1.05, 1.05)), -3.6, 2.6, 0, (10, 0, 30)), place(scan("orange_023", 7.4, 7000, rough=.42, bump=.4, grade=levels(1.06, 1.05, 1.05)), 4.8, 6, 0, (0, 20, 100))]


@food("pear", az=5)
def pear(): return [place(scan("pear_027", 9.4, 8000, rough=.45, bump=.3, grade=levels(1.1, 1.05, 1.05)), 0, 0, 0, (0, 0, 40)), place(scan("pear_029", 9, 8000, rough=.42, bump=.3, grade=levels(1.05, 1.05, 1.)), -7.6, 3.5, 0, (0, 12, 10))]


@food("mango", az=8)
def mango(): return settle([place(scan("mango_c", 11.5, 9000, rough=.36, bump=.15, coat=.15), 1.5, -2, .2, (0, 0, 20)), place(relax(scan("mango_b", 10.5, 9000, rough=.34, bump=.06, coat=.2, grade=levels(1.05, 1.15, 1.02)), 14), -5.6, 5, .2, (20, 0, 80))], friction=.9, damp=.6)


@food("avocado", az=0, el=32)
def avocado(): return [place(scan("avocado_a", 10.6, 2000, rough=.34, bump=.2, coat=.2, grade=levels(.98, 1, .9)), 2.6, -2, 0, (-72, 0, 24)), place(scan("ph:food_avocado_01", 10.6, 7000, rough=.5, bump=.1), -5, 4, 0, (80, 0, 60))]


@food("strawberry", az=0, el=28)
def strawberry(): return settle([place(scan("straw_a", 4.1, 11000, rough=.3, bump=.15, coat=.4), .4, -1.2, .2, (62, 0, 24)), place(scan("straw_c", 4., 9000, rough=.32, bump=.15, coat=.35, grade=levels(1, 1.02, 1.05)), -2.9, 1.1, .2, (70, 0, -50)), place(scan("straw_b", 4.9, 9000, rough=.34, bump=.15, coat=.3, grade=levels(1.06, 1.1, 1.05)), 2.3, 2.9, .2, (0, 0, 200))], friction=.95, damp=.6)


@food("cucumber", az=14, el=32)
def cucumber():
    im = bpy.data.images.load(f"{SRC}/acg/FoodCrossSectionSet002/FoodCrossSectionSet002_2K-JPG_Color.jpg"); used["slice"] = dict(name="Food Cross Section Set 002", by="ambientCG", licence="CC0", url="https://ambientcg.com/view?id=FoodCrossSectionSet002")
    a = place(scan("cucumber_017", 17, 7000, rough=.34, bump=.3, coat=.2, grade=levels(1.15, 1.1, 1.02)), -1, 2.2, 0, (90, 0, 78))
    return [a] + [cucumber_slice(im, k, x, y, r) for k, x, y, r in ((0, 1.2, -3.6, (0, 0, 0)), (1, 4.1, -2.6, (0, 24, 20)), (2, -2.4, -4.3, (0, 0, 80)))]


def cucumber_slice(im, k, x, y, rot, r=2.1, t=.55):
    """A round slice with the photo of a real one on both faces."""
    A = pixels(im)[::4, ::4, :3]; op = pixels(bpy.data.images.load(f"{SRC}/acg/FoodCrossSectionSet002/FoodCrossSectionSet002_2K-JPG_Opacity.jpg"))[::4, ::4, 0] > .5; from scipy import ndimage
    L, n = ndimage.label(op); b = [s for s in ndimage.find_objects(L) if (s[0].stop - s[0].start) > 60][k]; pic = np.where(op[..., None], A, (.2, .33, .1))[b]; pic = levels(1.22, 1.35, .85)(np.asarray(pic)); m = image(f"slice{k}", pic)
    a = np.arange(40) / 40 * 2 * np.pi; rim = 1 + .025 * np.sin(a * 5 + k) + .02 * np.sin(a * 9); rows = [(0, t / 2), (.5, t / 2), (.93, t / 2), (1, t / 2 - .07), (1, -t / 2 + .07), (.93, -t / 2), (.5, -t / 2), (0, -t / 2)]
    P = np.stack([np.stack([r * q * rim * np.cos(a), r * q * rim * np.sin(a), np.full(40, z)], -1) for q, z in rows]); o = grid("slice", P, True, [material(f"slice{k}", img=m, rough=.3, coat=.3)])
    me = o.data; uv = me.uv_layers[0].data; co = points(o)
    for l in me.loops: p = co[l.vertex_index]; uv[l.index].uv = (.5 + p[0] / r * .485, .5 + p[1] / r * .485)
    return place(o, x, y, 0, rot)


@food("sweet_corn", az=12, el=30)
def sweet_corn(): a = [place(scan(f"corn_{n}", s, 9000, rough=.34, bump=.35, coat=.2, grade=levels(1.08, 1.08, 1.05)), x, y, .3, (90, 0, r)) for n, s, x, y, r in (("022", 17.5, 0, -3, 80), ("025", 17, -.5, 2.6, 96))]; return settle(a + [place(scan("corn_012", 16.5, 9000, rough=.34, bump=.35, coat=.2, grade=levels(1.05, 1.05, 1.1)), .4, 0, 6, (90, 0, 62))], friction=.95, damp=.6)


@food("broccoli", az=0, el=20)
def broccoli(): return [place(scan("broccoli_002", 14, 14000, rough=.7, bump=.6, grade=levels(1.2, 1.18, 1.08)), 0, 0, 0, (0, 0, 20)), place(scan("broccoli_032", 9, 9000, rough=.7, bump=.5, grade=levels(1.2, 1.2, 1.05)), 9.4, -3, 0, (-62, 0, 40))]


@food("cauliflower", az=0, el=24)
def cauliflower(): return place(scan("cauli_a", 18, 22000, rough=.6, bump=.4), rot=(0, 0, 0))


@food("bell_pepper", az=0)
def bell_pepper(): return [place(scan("pepper_b", 10.5, 12000, rough=.2, bump=.05, coat=.5, grade=levels(1.15, 1.15, 1)), 0, 0, 0, (0, 0, 20)), place(scan("pepper_b", 9.6, 9000, 512, rough=.2, bump=.05, coat=.5, grade=levels(1.1, 1.15, 1)), -8.6, 4.6, 0, (78, 0, 130))]


@food("eggplant", az=10, el=30)
def eggplant(): a = scan("eggplant_a", 17, 2600, rough=.2, bump=.05, coat=.5); return settle([place(a, 0, -2, .2, (80, 0, 70)), place(copy(a), x=-1, y=5.4, z=.2, rot=(0, 30, 24), scale=.9)], friction=.95, damp=.6)


@food("beetroot", az=0, el=26)
def beetroot():
    red = lambda c: np.clip(mix("#3d0517", "#b01f4d", np.clip((c.mean(-1) - .25) * 1.35, 0, 1)), 0, 1)
    return [place(scan("beet_b", 7, 8000, rough=.28, bump=.3, coat=.35, grade=red), 3.8, -2.4, 0, (0, 0, -40)), place(scan("beet_a", 8.4, 9000, rough=.55, bump=.4, grade=levels(1.15, 1.15, .95)), -3.4, 1.6, 0, (28, 0, 30)), place(scan("beet_a", 7, 7000, 512, rough=.55, bump=.4, grade=levels(1.05, 1.1, .95)), 4.6, 5.4, 0, (-20, 30, 170))]


@food("cabbage", az=0)
def cabbage(): return place(scan("cabbage_b", 17, 15000, rough=.45, bump=.3, coat=.1))


@food("lettuce", az=0, el=26)
def lettuce(): return place(scan("lettuce_a", 20, 26000, rough=.5, bump=.3, coat=.1))


@food("mushrooms", az=-8, el=24)
def mushrooms(): g = levels(1.16, 1.12, .9); return [place(scan("mushroom_051", 5.4, 6000, rough=.6, bump=.3, grade=g), 0, -1, 0, (0, 0, 30)), place(scan("mushroom_055", 5.2, 6000, rough=.6, bump=.3, grade=g), -4.8, 2.4, 0, (74, 0, 40)), place(scan("mushroom_008", 4.8, 6000, rough=.6, bump=.3, grade=g), 4.6, 2.6, 0, (-58, 0, 60)), place(scan("mushroom_070", 4.4, 5000, rough=.6, bump=.3, grade=g), .6, 5, 0, (0, 0, 120))]


@food("pineapple", az=0, el=14)
def pineapple():
    def g(c): leaf = step(.05, -.02, c[..., 0] - c[..., 1] * 1.02)[..., None]; c = levels(1.12, 1.15, 1.05)(c); return np.clip(c * (1 - leaf) + c * np.array((.82, 1.18, .72)) * leaf, 0, 1)
    return place(scan("pineapple_011", 26, 20000, rough=.55, bump=.5, grade=g))


@food("watermelon", az=-6, el=24)
def watermelon(): return [place(scan("watermelon_052", 24, 9000, rough=.3, bump=.05, coat=.3, grade=levels(1.1, 1.1, 1.05)), -4, 7, 0, (0, 0, 30)), place(scan("watermelon_061", 21, 9000, rough=.35, bump=.25, coat=.2, grade=lambda c: levels(1.06, 1.02, 1.2, .03)(c) * np.where((c[..., 0] > c[..., 1] * 1.12)[..., None], np.array((1, .84, .84)), 1.)), 7.4, -9.4, 0, (0, 0, -34))]


@food("pumpkin", az=0, el=24)
def pumpkin(): return [place(scan("pumpkin_027", 17, 12000, rough=.5, bump=.3, grade=levels(1.15, 1.15, 1.05)), 7, -4, 0, (0, 0, -28)), place(scan("pumpkin_036", 19, 9000, rough=.42, bump=.2, coat=.1, grade=levels(1.35, 1.25, 1.1)), -7, 8, 0, (0, 0, 40))]


@food("potatoes", az=0, el=28)
def potatoes(): g = levels(1.1, 1.08, .98); return settle([place(scan(f"potato_{n}", s, 6000, rough=.62, bump=.4, grade=g), x, y, .2, r) for n, s, x, y, r in (("056", 9, 0, -2, (90, 0, 70)), ("055", 8.4, -6, 4, (90, 0, 20)), ("023", 8, 5.6, 4.4, (10, 0, 140)))], friction=.95, damp=.6)


@food("sweet_potato", az=6, el=28)
def sweet_potato(): return [place(scan("swpot_a", 27, 18000, 1536, rough=.6, bump=.3, keep=lambda p: p[:, 0] > -4), 0, 2, 0), place(scan("swpot_a", 27, 6000, 1024, rough=.6, bump=.3, keep=lambda p: p[:, 0] < -5), -3.4, -6.4, 0, (0, 0, 10)), place(scan("sweet_potato_024", 15, 6000, 1024, rough=.6, bump=.4, grade=lambda c: np.clip(c * np.array((1.16, .86, .8)) * 1.02, 0, 1)), 8.6, -5.4, 0, (90, 0, 64))]


@food("yam", az=0, el=26)
def yam(): g = levels(1.18, 1.15, 1.0); return [place(scan("yam_028", 13, 7000, rough=.75, bump=.6, grade=g), 2.5, -4, 0, (82, 0, -62)), place(scan("yam_018", 15, 7000, rough=.75, bump=.6, grade=g), -4, 3.4, 0, (90, 0, 66)), place(scan("yam_015", 15, 7000, rough=.75, bump=.6, grade=g), 9, 5.6, 0, (0, 0, 10))]


@food("plantain", az=8, el=32)
def plantain():
    def green(c): c = np.asarray(c); y = np.clip((np.minimum(c[..., 0], c[..., 1]) - c[..., 2]) * 3.2 - .2, 0, 1)[..., None]; return np.clip(c * (1 - y) + np.stack([c[..., 0] * .52, c[..., 1] * .71, c[..., 2] * .66], -1) * y, 0, 1)
    one = lambda keep, f: scan("ph:bananas", 40, f, 1024, rough=.48, bump=.2, grade=green, keep=keep)
    return [place(one(lambda p: p[:, 0] > 10, 30000), -2, 4, 0, (0, 0, 38), 1.25), place(one(lambda p: (p[:, 0] > -6) & (p[:, 0] < np.where(p[:, 1] > 6, 1, .45)), 14000), 7.5, -6.5, 0, (0, 0, 64), 1.3), place(one(lambda p: (p[:, 0] > np.where(p[:, 1] > 6, 1, .45)) & (p[:, 0] < 10), 14000), -6, -9.5, 0, (0, 0, 12), 1.3)]


@food("papaya", az=4, el=34)
def papaya():
    a = scan("papaya_a", 21, 9000, rough=.42, bump=.15, coat=.1); lo, hi = box(a); ax = int(np.argmax(hi - lo)); R = [None, (0, 0, 90), (0, 90, 0)][ax]; a = place(a, rot=R) if R else a
    h, rim, mid = halve(copy(a)); def_ = lambda q: -2.1 * np.clip(1 - (q / .58) ** 2.4, 0, 1)
    def col(q, n): c = mix("#e0501c", "#f4862c", step(.45, .9, q) * .8 + n * .25); c = mix(c, "#b83c17", step(.6, .5, q) * .55); c = mix(c, "#f6c04a", step(.93, .975, q)); return c
    c = cap(rim, mid, def_, col, rough=.28, coat=.3); m = material("papaya_seed", "#15120f", rough=.18, coat=.6); seeds = []; k = 0
    while len(seeds) < 110:
        k += 1; t, q = k * 2.39996, .54 * math.sqrt((k % 110 + .5) / 110); i = int(t / (2 * math.pi) * len(rim)) % len(rim); e = mid + (rim[i] - mid) * q; r = random.uniform(.24, .33); seeds.append(place(surf("seed", bean(r * 2.3, r * 1.8, r * 1.7, rough=.06, seed=k), 9, 7, m), e[0], e[1], e[2] + def_(q) - .05 + random.uniform(0, .28), (random.uniform(0, 90), 0, random.uniform(0, 180))))
    half = join([h, c] + seeds, "half"); return [place(a, -2.5, 6.4, 0, (0, 0, 12)), place(half, 2, -4, 0, (24, 0, -10))]


@food("guava", az=0, el=40)
def guava(): return place(scan("guava_a", 9, 16000, rough=.4, bump=.3, coat=.15), rot=(0, 0, 180))


@food("passion_fruit", az=0, el=36)
def passion():
    a = scan("passion_a", 6.2, 9000, rough=.5, bump=.3, grade=levels(1, .95, 1.1)); b = place(copy(a), rot=(0, 30, 0)); drop = lambda p: p[:, 0] > float(box(b)[0][0]) + 1.5; cut(b, drop); h, rim, mid = halve(b); deep = lambda q: -1.25 * np.clip(1 - (q / .84) ** 3, 0, 1)
    c = cap(rim, mid, deep, lambda q, n: mix(mix("#f0c9b4", "#fbeee0", n), "#7c2c3a", step(.95, .99, q)), rough=.4, coat=.2); yy, xx = np.mgrid[0:1:64j, 0:1:128j]; sac = bean(.82, .56, .5, 0, 0, 2); pic = lambda p, u, v: mix("#f2a516", "#3b1706", step(1.25, .55, np.hypot((np.asarray(v) - .52) / .24, p[..., 2] * 0 + (np.abs(((np.asarray(u) + .25) % 1) - .5) - .5 + .5) / .42)) * .0 + step(.62, .25, np.hypot(p[..., 0] / .26, p[..., 1] / .2) * .5) * .88)
    m = material("pulp", img=image("pulp", paint(sac, pic, 128, 64)), rough=.1, coat=.7); R = np.linalg.norm(rim - mid, axis=1).mean(); pulp = []
    for k in range(64): q = .76 * math.sqrt((k + .5) / 64); i = int(k * 2.39996 / (2 * math.pi) * len(rim)) % len(rim); e = mid + (rim[i] - mid) * q; pulp.append(place(surf("sac", sac, 10, 7, m), e[0], e[1], e[2] - .62 - .5 * (q / .76) ** 2 * 0 + .2 * (1 - (q / .76) ** 2) + random.uniform(-.06, .1), (random.uniform(-25, 25), random.uniform(-25, 25), k * 137.5 + 90)))
    half = join([h, c] + pulp, "half"); return [place(a, -2.9, 1.5, 0, (0, 0, 20)), place(half, 2.5, -1.2, 0, (22, 6, 0))]


@food("grapes", az=0, el=30)
def grapes(): g = lambda c: np.clip(mix("#1c0f24", "#8a6a9a", np.clip((c.mean(-1) - .1) * 1.5, 0, 1)) * (c[..., 1] < c[..., 0] * 1.18)[..., None] + c * (c[..., 1] >= c[..., 0] * 1.18)[..., None], 0, 1); return place(scan("grapes_a", 18, 30000, rough=.34, bump=0, coat=.15, grade=g), rot=(84, 0, 74))


@food("chicken", az=20, el=26)
def chicken(): b = plate("white", 13.5); return [b, rest(scan("chicken_a", 21, 16000, rough=.34, bump=.35, coat=.3), b, 0, 0, (0, 0, 30), -.3)]


@food("goat", az=0, el=34)
def goat():
    m = drop_small(scan("goat_a", 30, 18000, 1536, rough=.4, bump=.4, coat=.25, keep=lambda p: ((p[:, 0] / 13.1) ** 2 + ((p[:, 1] - .3) / 8.5) ** 2 < 1) & (p[:, 2] > -2.3), grade=levels(1.08, 1.08, 1.05))); d = oval(bowl("dark", 14.6, 5.), 1., .69); return [d, place(m, 0, 0, 1.15)]


@food("tilapia", az=0, el=38)
def tilapia():
    b = board(33); f = scan("tilapia_a", 28, 3600, 1536, rough=.28, bump=.15, coat=.4, grade=levels(1.12, 1.12, 1.05)); return [b, rest(f, b, 0, 1.2, (0, 90, 90)), rest(scan("ph:lemon", 7, 3500, 512, rough=.36, bump=.25, coat=.2, grade=levels(1.14, 1.18, 1.08)), b, 11, -6.4, (80, 0, 30))]


@food("salmon", az=-20, el=38)
def salmon():
    f = drop_small(scan("salmon_b", 27, 20000, 1536, rough=.36, bump=.35, coat=.25, keep=lambda p: (np.hypot(p[:, 0] + .1, p[:, 1]) < 11.7) & (p[:, 2] > -2.2), grade=levels(1.06, 1.05, 1.05))); return [plate("dark", 13.6), place(f, 0, 0, .62)]


@food("sardines", az=-24, el=36)
def sardines(): return place(scan("sardines_a", 12, 22000, 1024, rough=.3, bump=.0))


@food("shrimp", az=0, el=42)
def shrimp():
    g = lambda c: np.clip(levels(1.12, 1.12, 1.25)(c) * np.array((1.12, .96, .86)), 0, 1); a = drop_small(scan("shrimp_a", 19, 26000, 1536, crumbs=0, rough=.34, bump=.1, coat=.35, grade=g, keep=lambda p: p[:, 0] < 6.2), .0005); reduce(a, 17000); b = plate("dark", 10.5); return [b, rest(a, b, -.4, 1.9, (0, 0, 10), -.1), rest(copy(a), b, .6, -1.4, (0, 0, -8), .15), rest(copy(a), b, -.3, -4.9, (0, 0, 14), .1)]


@food("pizza", az=0, el=42)
def pizza(): b = board(35); return [b, rest(scan("pizza_a", 29, 22000, 2048, rough=.45, bump=.5, coat=.15, grade=levels(1.1, 1.1, 1.05)), b, 0, 0, (0, 0, 0), -.1)]


@food("burger", az=0, el=18)
def burger(): return place(scan("burger_a", 11.5, 24000, 1024, rough=.36, bump=.15, coat=.15))


@food("fries", az=0, el=34)
def fries(): b = plate("white", 11); return [b, rest(drop_small(scan("burger_b", 39, 26000, 2048, rough=.5, bump=.5, keep=lambda p: (p[:, 0] < -3.9) & (p[:, 2] > -5.45), grade=levels(1.12, 1.12, 1.05)), .01), b, 0, 0, (0, 0, 90), -.15)]


@food("pasta", az=0, el=34)
def pasta(): return place(scan("pasta_a", 24, 26000, 1024, rough=.36, bump=.15, coat=.2))


@food("white_bread", az=10, el=30)
def white_bread(): a = scan("bread_a", 15, 6000, 1536, rough=.85, bump=.35, grade=levels(1.16, 1.25, .82)); return [place(a, 0, -3, 0, (0, 0, 20)), place(copy(a), x=1, y=-1.4, z=1.9, rot=(0, 7, 28)), place(copy(a), x=-.6, y=-1.8, z=3.8, rot=(0, -5, 12))]


@food("wholemeal_bread", az=0, el=28)
def wholemeal_bread(): return place(scan("bread_d", 15, 14000, 1024, rough=.8, bump=.6))


@food("cheese", az=0, el=28)
def cheese(): return place(scan("cheese_a", 18, 2600, 1024, rough=.5, bump=.3, grade=levels(1, 1, 1.25, .08)))


@food("butter", az=10, el=34)
def butter(): return place(scan("butter_a", 22, 3600, 1024, rough=.4, bump=.1))


@food("egg", az=0, el=34)
def egg():
    sh = lambda u, v: (lambda t, q: (t * 2.85 - .12 * (1 - t * t), q * np.cos(2 * np.pi * np.asarray(u)) * 2.15 * (1 - .1 * t), q * np.sin(2 * np.pi * np.asarray(u)) * 2.15 * (1 - .1 * t)))(-np.cos(np.pi * np.asarray(v)), np.sin(np.pi * np.asarray(v)))
    w = material("white", img=image("white", paint(sh, lambda p, u, v: mix("#f3efe6", "#fffdf8", noise(p, .6, 3) * .5 + .6), 256, 128)), rough=.28, sss=.2, coat=.3); out = []
    for x, y, r in ((-1.5, -3, (16, 0, 28)), (4.5, -1.9, (24, 6, -36))):
        h, rim, mid = halve(surf("egg", sh, 44, 30, w)); yolk = lambda q: .07 * step(.62, .5, q) - .05 * np.exp(-((q - .6) / .05) ** 2)
        col = lambda q, n: mix(mix(mix("#f7f2e8", "#fffdf7", n), "#a9a878", np.exp(-((q - .6) / .025) ** 2) * .55), mix("#e9a91e", "#ffd35a", n * 1.1), step(.605, .575, q)); out.append(place(join([h, cap(rim, mid, yolk, col, rough=.42, bump=.2, coat=.12)], "half"), x, y, 0, r))
    return [place(scan("egg_a", 5.9, 2200, 1024, rough=.5, bump=.2), -3.5, 2.4, 0, (76, 0, 40)), place(surf("peeled", sh, 44, 30, w), 2.5, 3.4, 0, (0, 0, 24))] + out


@food("banana", az=-14, el=26)
def banana(): return [place(scan("ph:bananas", 40, 30000, 1024, rough=.45, bump=.15, keep=lambda p: p[:, 0] > 10), 0, 0, 0, (0, 0, 0)), place(scan("ph:bananas", 40, 14000, 1024, rough=.45, bump=.15, keep=lambda p: p[:, 0] < -14.6), 9.5, -5.5, 0, (0, 0, -52))]


@food("kale", az=0, el=32)
def kale(): return place(scan("cabbage_d", 30, 26000, 2048, rough=.5, bump=.3, grade=levels(1.1, 1.08, 1.2)))


@food("amaranth", az=0, el=40)
def amaranth():
    b = bowl("white", 7, 5.4); r = heap("LeafSet018", lambda c: levels(.86, .8, 1.05)(c) * np.array((.5, .7, .38)), 120, 8.1, 2.1, (3.8, 5.8), 5, tilt=12, crumple=.5)
    for o in r: o.data.transform(Matrix.Translation(V((0, 0, 3.7)))); q = points(o); d = np.hypot(q[:, 0], q[:, 1]); f = np.minimum(1, 6.5 / np.maximum(d, 1e-3)); q[:, :2] *= f[:, None]; q[:, 2] = np.maximum(q[:, 2], 3.3 + .28 * np.maximum(d * f - 3, 0)); set_points(o, q)
    return [b, base(6.1, 3.7, 4.6, "#1c3012")] + r
