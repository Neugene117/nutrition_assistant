"""The foods that fall onto the paper on the login page.   python hero.py <out folder> [--poster]

hero.glb    one light model per food, each with a few balls that stand for its shape in the physics (extras: balls)
hero.png    the same foods as a path-traced picture, for computers that cannot draw 3D quickly
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *
import scanned  # noqa: F401

out = sys.argv[1]; os.makedirs(out, exist_ok=True); reset(5); used.clear()
# name, scan, longest side in cm, triangles, settings
FOODS = [
    ("tomato", "tomato_026", 7.4, 3000, dict(rough=.26, bump=.08, coat=.4, grade=levels(1.1, 1.1, 1.12))), ("tomato2", "tomato_020", 7.8, 2800, dict(rough=.26, bump=.08, coat=.4, grade=levels(1.1, 1.12, 1.1))),
    ("apple", "ph:food_apple_01", 8, 2600, dict(rough=.3, bump=.1, coat=.35)), ("green", "apple_048", 7.8, 2400, dict(rough=.32, bump=.1, coat=.3, grade=levels(1.08, 1.1, 1.15))),
    ("orange", "orange_014", 8, 2600, dict(rough=.42, bump=.4, grade=levels(1.06, 1.05, 1.05))), ("half", "orange_a", 7.8, 900, dict(rough=.36, bump=.3, coat=.2)),
    ("lemon", "ph:lemon", 8.6, 2400, dict(rough=.36, bump=.2, coat=.2, grade=levels(1.14, 1.18, 1.08))), ("lime", "ph:food_lime_01", 6.2, 2200, dict(rough=.34, bump=.2, coat=.2)),
    ("pepper", "pepper_b", 11, 4200, dict(rough=.2, bump=.03, coat=.5, grade=levels(1.15, 1.15, 1))), ("carrot", "carrot_001", 18, 2600, dict(rough=.5, bump=.3, grade=levels(1.12, 1.12, 1.15))), ("carrot2", "carrot_003", 16.5, 2400, dict(rough=.5, bump=.3, grade=levels(1.12, 1.12, 1.15))),
    ("mango", "mango_c", 11.5, 3000, dict(rough=.36, bump=.1, coat=.15)), ("avocado", "avocado_a", 10.8, 2000, dict(rough=.34, bump=.15, coat=.2, grade=levels(.98, 1, .9))), ("egg", "egg_a", 6, 1400, dict(rough=.5, bump=.15, grade=levels(1.1, 1.16, .56))),
    ("banana", "ph:bananas", 40, 30000, dict(rough=.45, bump=.15, keep=lambda p: p[:, 0] > 10)), ("strawberry", "straw_a", 4.6, 3000, dict(rough=.3, bump=.1, coat=.4)), ("strawberry2", "straw_c", 4.4, 2800, dict(rough=.3, bump=.1, coat=.35)),
    ("onion", "onion_015", 7.8, 2800, dict(rough=.34, bump=.25, coat=.15, grade=levels(1.12, 1.15, 1.05))), ("mushroom", "mushroom_051", 5.6, 2400, dict(rough=.6, bump=.25, grade=levels(1.16, 1.12, .9))), ("eggplant", "eggplant_a", 16, 2000, dict(rough=.2, bump=.03, coat=.5)),
    ("broccoli", "broccoli_002", 13, 6000, dict(rough=.7, bump=.5, grade=levels(1.2, 1.18, 1.08))), ("corn", "corn_022", 17, 3800, dict(rough=.34, bump=.3, coat=.2, grade=levels(1.08, 1.08, 1.05))), ("potato", "potato_056", 9, 2200, dict(rough=.62, bump=.35, grade=levels(1.1, 1.08, .98))), ("pear", "pear_027", 9.6, 2600, dict(rough=.45, bump=.25, grade=levels(1.1, 1.05, 1.05))),
]


def balls(o, most=9):
    """Fills a food with as few balls as possible: first the biggest that fits, then the next one in the space that is left."""
    from scipy.spatial import cKDTree
    me = o.data; me.calc_loop_triangles(); p = points(o); t = np.empty(len(me.loop_triangles) * 3, "i4"); me.loop_triangles.foreach_get("vertices", t); tree = BVHTree.FromPolygons(p.tolist(), t.reshape(-1, 3).tolist()); lo, hi = p.min(0), p.max(0); st = float((hi - lo).max()) / 30
    g = np.stack(np.meshgrid(*[np.arange(a + st / 2, b, st) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3); far = V((float(hi[0]) * 3 + 50, .31, .17)); ins = []
    for q in g:
        n, s = 0, V(q.tolist()); d = (far - s).normalized()
        while n < 40:
            h = tree.ray_cast(s, d)
            if h[0] is None: break
            n += 1; s = h[0] + d * 1e-3
        if n % 2: ins.append(q)
    ins = np.array(ins); r = np.array([tree.find_nearest(V(q.tolist()))[3] for q in ins]); left = np.ones(len(ins), bool); res = []; big = r.max()
    for _ in range(most):
        if not left.any(): break
        i = int(np.argmax(np.where(left, r, 0)))
        if r[i] < big * .34: break
        res.append([*ins[i], float(r[i])]); left &= np.linalg.norm(ins - ins[i], axis=1) > r[i] * 1.06
    return res


objs = []
for name, src, size, faces, kw in FOODS:
    o = scan(src, size, faces, 512, **kw); place(o)
    if len(o.data.polygons) > 7000: m = o.modifiers.new("d", "DECIMATE"); m.ratio = 5600 / len(o.data.polygons); only(o); bpy.ops.object.modifier_apply(modifier="d")
    lo, hi = box(o); o.data.transform(Matrix.Translation(V((-(lo + hi) / 2).tolist()))); o.name = o.data.name = name; u = o.data.uv_layers; u[0].name = "UVMap"; objs.append(o)
if "--poster" not in sys.argv:
    s = bpy.context.scene; s.cycles.samples = 96; s.cycles.use_denoising = False; s.cycles.max_bounces = 2; world(1.)
    for o in objs: o.hide_render = True
    for o in objs:
        o.hide_render = False; B = balls(o); c = o.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); o.data.color_attributes.active_color = c; old = []
        for m in o.data.materials: b = m.node_tree.nodes["Principled BSDF"]; old.append(b.inputs["Metallic"].default_value); b.inputs["Metallic"].default_value = 0
        only(o); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS"); o.hide_render = True
        o["balls"] = [round(float(x), 4) for q in B for x in (q[0] / 10, q[2] / 10, -q[1] / 10, q[3] / 10)]
        for m in o.data.materials:
            b = m.node_tree.nodes["Principled BSDF"]
            for k in ("Transmission Weight", "Coat Weight", "Subsurface Weight"): b.inputs[k].default_value = 0
        print("OK", o.name, len(B), "balls", len(o.data.polygons), flush=True)
    for o in objs: o.hide_render = False; o.data.transform(Matrix.Scale(.1, 4))
    only(*objs); bpy.ops.export_scene.gltf(filepath=f"{out}/hero.glb", export_format="GLB", use_selection=True, export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_yup=True, export_animations=False, export_tangents=False)
    json.dump(list(used.values()), open(f"{out}/hero.json", "w"), ensure_ascii=False)
else:  # the same heap as on the page: seen from the same height, with the paper free above it for the headline
    by = {o.name: o for o in objs}; random.seed(int(os.environ.get("SEED", 4))); more = [copy(by[n]) for n in ("tomato", "strawberry", "strawberry2", "lemon", "egg", "mushroom", "orange", "strawberry", "lime", "banana", "apple", "pepper", "carrot", "avocado", "green", "onion", "half", "tomato2", "strawberry2", "potato", "broccoli", "pear", "mushroom", "egg")]; allo = objs + more; wall = []
    random.shuffle(allo); X, B, F = 47, 9, -17
    for x, y, a, b in ((0, B + 1, 160, 2), (0, F - 1, 160, 2), (-X - 1, 0, 2, 90), (X + 1, 0, 2, 90)): bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 30)); w = bpy.context.object; w.scale = (a, b, 120); bake_transform(w); wall.append(w)
    for i, o in enumerate(allo): place(o, -X + 7 + (i * .618034 % 1) * (2 * X - 14), random.uniform(F + 6, B - 6), 2 + i // 8 * 15, [random.uniform(0, 360) for _ in "xyz"])
    settle(allo, wall, frames=240, friction=.6, bounce=.12, damp=.22, drop=-500)
    for w in wall: bpy.data.objects.remove(w)
    picture(f"{out}/hero.png", allo, spp=int(os.environ.get("SPP", 64)), az=0, el=44.7, lens=75, margin=1.0, size=(2400, 1000))
