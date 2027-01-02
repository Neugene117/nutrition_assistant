"""The kitchen of the robot page: real furniture (Poly Haven, Objaverse) on the 14 x 10 floor of the simulation, the robot and a box.
python kitchen.py <out folder> [room robot carton]      1 tile = 1 m = 100 units here = 1 unit in the browser"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *

out = sys.argv[1]; todo = sys.argv[2:] or ["room", "robot", "carton"]; os.makedirs(out, exist_ok=True); W, H = 14, 10


def at(o, x, y, w, d, turn=0, size=None, lift=0., dx=0, dy=0):
    """Puts furniture on its tiles; size = (width, depth, height) in cm."""
    place(o, rot=(0, 0, turn)); lo, hi = box(o)
    if size: o.data.transform(Matrix.Diagonal([s / max(float(b - a), 1e-6) if s else 1 for s, a, b in zip(size, lo, hi)] + [1]))
    return place(o, (x + w / 2 - W / 2) * 100 + dx, -((y + d / 2 - H / 2) * 100) + dy, lift)


def dense(o, edge=11.):
    """More corners on big flat parts, so that soft shadows can be stored in them."""
    b = bmesh.new(); b.from_mesh(o.data)
    for _ in range(6):
        e = [x for x in b.edges if x.calc_length() > edge]
        if not e: break
        bmesh.ops.subdivide_edges(b, edges=e, cuts=1); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    b.to_mesh(o.data); b.free(); return o


def sheet(name, w, h, n, m, mat):
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(-h / 2, h / 2, m)); return grid(name, np.stack([x, y, x * 0], -1), False, [mat])


def tiles():
    """Floor of large concrete tiles: every tile is another piece of the same photographed concrete."""
    a = pixels(shrink(bpy.data.images.load(f"{SRC}/acg/Concrete034/Concrete034_1K-JPG_Color.jpg"), 1024))[..., :3]; used["Concrete034"] = dict(name="Concrete034", by="ambientCG", licence="CC0", url="https://ambientcg.com/view?id=Concrete034"); t = 146; f = np.zeros((H * t, W * t, 3)); rng = np.random.default_rng(3); k = a[::3, ::3]; k = np.tile(k, (4, 3, 1)); v, u = np.mgrid[0:t, 0:t]; d = np.minimum(np.minimum(u, t - 1 - u), np.minimum(v, t - 1 - v))
    for r in range(H):
        for c in range(W): y, x = rng.integers(0, 330, 2); q = k[y:y + t, x:x + t]; q = q / q.mean() * (.80 + .05 * rng.random()) * np.array((1, 1.0, .985)); q = q * (1 - .42 * step(1.9, .6, d))[..., None] * (1 + .03 * step(4, 2, d) * step(1, 2, d))[..., None]; f[r * t:(r + 1) * t, c * t:(c + 1) * t] = q
    return image("floor", np.clip(f, 0, 1))


if "room" in todo:
    reset(3); S = lambda n, s, f=5000, **k: dense(scan(n, s, f, 1024, **k), 27); o = []
    fl = sheet("floor", W * 100, H * 100, 57, 41, material("floor", img=tiles(), rough=.5, tint=False)); rim = lathe("slab", [(0, 0)], 4) if 0 else None; bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -6)); sl = bpy.context.object; sl.scale = (W * 100 + 6, H * 100 + 6, 11.6); bake_transform(sl); sl.data.materials.append(material("slab", "#d9dcdc", rough=.8)); sl.data.uv_layers.active or sl.data.uv_layers.new(name="UVMap"); dense(sl, 120); o += [fl, sl]
    pl = shrink(bpy.data.images.load(f"{SRC}/acg/Plaster001/Plaster001_1K-JPG_Color.jpg"), 1024, levels(1.3, 1.3, .2)); used["Plaster001"] = dict(name="Plaster001", by="ambientCG", licence="CC0", url="https://ambientcg.com/view?id=Plaster001"); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, H * 50 + 8, 125)); w = bpy.context.object; w.scale = (W * 100 + 6, 10, 262); bake_transform(w); w.data.materials.append(material("wall", img=pl, rough=.9, bump=.2)); only(w); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.cube_project(cube_size=180); bpy.ops.object.mode_set(mode="OBJECT"); o.append(dense(w, 34))
    fr = S("fridge_a", 229, 2500, rough=.3, bump=0, keep=lambda p: p[:, 0] < 0); o.append(at(fr, 0, 0, 1, 1, 0, (66, 66, 190), dx=-12)); o.append(at(S("ph:drawer_cabinet", 188, 4000, rough=.55), 1, 0, 1, 1, 0, (114, 50, 190), dx=-16))
    o.append(at(S("kitchen_a", 161, 7000, rough=.4, bump=0), 3, 0, 2, 1, 0, (184, 68, 0), dx=0)); o.append(at(S("ph:modern_wooden_cabinet", 244, 5000, rough=.5), 5, 0, 4, 1, 0, (372, 66, 90)))
    for x in (3.1, 5.3, 7.2): o.append(at(S("wallcab_a", 100, 900, rough=.5, bump=.1), x, 0, 1.8, 1, 0, (176, 40, 62), lift=158, dy=26))
    for i, (x, y, z, r) in enumerate(((12, .12, 0, 0), (12.02, 1.0, 0, 180), (12, .15, 46, 180), (12.03, 1.02, 46, 0))): o.append(at(S("ph:wooden_crate_02", 117, 1500, rough=.6, bump=.3), x, y, 2, 1, 90 + r, (172, 84, 46), lift=z))
    for y in (4, 6): o.append(at(S("ph:WoodenTable_03", 150, 3200, rough=.55, bump=.2), 13, y, 1, 2, -90, (64, 190, 100)))
    o.append(at(S("ph:chinese_console_table", 230, 3000, rough=.45, bump=.2), 0, 5, 1, 3, 90, (62, 284, 70)))
    o.append(at(S("ph:painted_wooden_table", 240, 3000, rough=.6, bump=.3), 5, 4, 4, 2, 0, (384, 184, 85))); o.append(at(S("ph:wooden_table_02", 113, 2500, rough=.45, bump=.2), 3, 8, 3, 1, 0, (284, 86, 75)))
    for x in (9, 10, 11): o.append(at(S("ph:wicker_basket_01", 38, 7000, rough=.7, bump=.3, tex=1024) if 0 else scan("ph:wicker_basket_01", 38, 3800, 1024, rough=.7, bump=.3), x, 9, 1, 1, 0, (90, 68, 42)))
    o.append(place(scan("ph:brass_pot_01", 30, 1600, 512, rough=.25, bump=0), (4.55 - 7) * 100, 455, 90)); o.append(place(scan("ph:potted_plant_04", 30, 3000, 512, rough=.6, bump=.2), (8.6 - 7) * 100, 462, 90, (0, 0, 0))); o.append(place(scan("fruitbowl_a", 40, 3500, 1024, rough=.4, bump=.2), (5.7 - 7) * 100, 458, 90))
    b = join(o, "body"); b.data.transform(Matrix.Translation(V((0, 0, 0)))); s = bpy.context.scene; sh, light = soft_shadows(b, None, 64, size=384)
    lo, hi = box(b)
    for m in b.data.materials: bs = m.node_tree.nodes["Principled BSDF"]; [setattr(bs.inputs[k], "default_value", 0) for k in ("Transmission Weight", "Coat Weight", "Subsurface Weight")]
    for n in [a.name for a in b.data.color_attributes]: b.data.color_attributes.remove(b.data.color_attributes[n])
    a = b.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[light, np.ones(len(light))].astype("f4").ravel()); b.data.color_attributes.active_color = a
    bake_transform(sh); sh.data.transform(Matrix.Translation(V((0, 0, -12))))
    for x in (b, sh): x.data.transform(Matrix.Scale(.01, 4))
    only(b, sh); bpy.ops.export_scene.gltf(filepath=f"{out}/kitchen.glb", export_format="GLB", use_selection=True, export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_yup=True, export_animations=False, export_tangents=False); print("OK room", sum(len(p.vertices) - 2 for p in b.data.polygons)); json.dump(list(used.values()), open(f"{out}/kitchen.json", "w"), ensure_ascii=False)


def rounded(name, w, d, h, r, mat, z=0, x=0, y=0, seg=5, tilt=0):
    """A box with soft edges: the outline is a rounded rectangle, top and bottom edges are rounded too."""
    a = []
    for cx, cy, t0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)): a += [(cx, cy, math.cos(rad(t0 + 90 * k / seg)), math.sin(rad(t0 + 90 * k / seg))) for k in range(seg + 1)]
    a = np.array(a); q = min(r, h / 2, 2.4); rows = [(0, 0)] + [(r - q + q * math.sin(rad(18 * k)), q - q * math.cos(rad(18 * k))) for k in range(6)]; P = [np.stack([a[:, 0] * 0, a[:, 1] * 0, np.zeros(len(a))], -1)]
    for rr, zz in rows[1:]: P.append(np.stack([a[:, 0] + a[:, 2] * rr, a[:, 1] + a[:, 3] * rr, np.full(len(a), zz)], -1))
    for k in np.linspace(0, 1, max(2, int(h / 9)))[1:-1]: P.append(np.stack([a[:, 0] + a[:, 2] * r, a[:, 1] + a[:, 3] * r, np.full(len(a), q + (h - 2 * q) * k)], -1))
    for rr, zz in rows[:0:-1]: P.append(np.stack([a[:, 0] + a[:, 2] * rr, a[:, 1] + a[:, 3] * rr, np.full(len(a), h - zz)], -1))
    P.append(np.stack([a[:, 0] * 0, a[:, 1] * 0, np.full(len(a), h)], -1)); o = grid(name, np.array(P), True, [mat]); smooth(o, 40); o.data.transform(Matrix.Translation(V((x, y, z))) @ Euler((rad(tilt), 0, 0)).to_matrix().to_4x4()); return o


if "robot" in todo:
    reset(4); white, dark, rubber, glass = material("shell", "#f1f3f3", rough=.28, coat=.3), material("tray", "#2a2f32", rough=.55), material("rubber", "#15181a", rough=.8), material("screen", "#050708", rough=.06, coat=.6); glow, mark = material("glow", "#dff4ff", rough=.4, lit=1.6), material("mark", "#ffc933", rough=.45)
    o = [rounded("skirt", 50, 50, 9, 14, rubber, 2.5), rounded("base", 54, 54, 17, 15, white, 9), rounded("band", 54.4, 54.4, 2.2, 15.1, mark, 21.2), rounded("back", 44, 9, 78, 4, white, 24, 0, 20.5), rounded("foot", 46, 46, 2.6, 12, dark, 26)]
    for z in (52, 78): o.append(rounded("tray", 48, 42, 2.6, 8, dark, z, 0, -1)); o.append(rounded("lip", 48.8, 42.8, 1.2, 8.3, white, z - .8, 0, -1))
    o += [rounded("neck", 12, 7, 15, 3, white, 98, 0, 20.5), rounded("head", 36, 7, 25, 3.2, white, 108, 0, 19.5, tilt=-9), rounded("screen", 31.5, 1.6, 20, .78, glass, 110.3, 0, 15.9, tilt=-9), rounded("sensor", 20, 1.4, 4, .69, glass, 14.6, 0, -26.6)]
    for x in (-6.5, 6.5): o.append(rounded("eye", 2.6, .8, 7, .39, glow, 116.5, x, 14.3, tilt=-9))
    for x in (-20, 20):
        for y in (-15, 15): w = lathe("wheel", [(0, -2), (4.6, -2), (5, -1.4), (5, 1.4), (4.6, 2), (0, 2)], 24, rubber); w.data.transform(Matrix.Translation(V((x, y, 5))) @ Euler((0, rad(90), 0)).to_matrix().to_4x4()); o.append(w)
    b = join([dense(x, 9) for x in o], "body"); picture(f"{out}/robot.png", [b], 480, 16, 28, 16); sh, light = soft_shadows(b, None, 128); export(f"{out}/robot.glb", b, light, sh); print("OK robot", len(b.data.polygons))
    # export() works in units of 10 cm; the room uses metres
if "carton" in todo:
    reset(5); b = scan("ph:cardboard_box_01", 74, 2400, 1024, rough=.85, bump=.3); place(b); sh, light = soft_shadows(b, None, 96); export(f"{out}/carton.glb", b, light, sh); print("OK carton")
