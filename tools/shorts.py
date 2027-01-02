"""Sews light athletic shorts for the man of the 3D body and lets the cloth fall around him.
python shorts.py <skin model without compression .glb> <out .glb> [picture.png]     needs bpy, numpy, scipy"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "food3d"))
from kit import *

src, out = sys.argv[1:3]; reset(2); bpy.context.scene.unit_settings.scale_length = 1; bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update(); O = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
for o in O.values(): o.data.transform(o.matrix_world); o.parent = None; o.matrix_world.identity(); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.materials.clear()
skin, old = O["skin"], O["shorts"]


def normals(o): a = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("normal", a); return a.reshape(-1, 3)


# the pattern: two straight legs, closed by a soft band at the waist
HEM, CROTCH, TOP = .588, .748, .951
NH, NI = 66, 34                                                  # points round the hip half, points across the crotch
skin.data.calc_loop_triangles(); tree = BVHTree.FromPolygons(points(skin).tolist(), [tuple(t.vertices) for t in skin.data.loop_triangles])
def half(z):
    """Half of the outline at one height, from the middle of the front round the side to the middle of the back."""
    k = np.clip((z - CROTCH) / (.914 - CROTCH), 0, 1); a = np.linspace(-np.pi / 2, np.pi / 2, NH); w, d, cy = .191 - .030 * k ** 1.6, .146 - .017 * k, .016 - .001 * k; P = np.stack([w * np.cos(a) ** .9, d * np.sin(a) + cy], 1)
    if z > .905:                                                 # the band lies on the skin
        for i, (x, y) in enumerate(P):
            c, n_, _, _ = tree.find_nearest(V((float(x), float(y), float(max(z, .9165))))); t = min(1, (z - .905) / .012); P[i] += (np.array(c)[:2] + np.array(n_)[:2] * .0042 - P[i]) * t
        P[0, 0] = P[-1, 0] = 0
    return P


def leg(z):
    """Outline of a trouser leg: it starts as the D shape of the crotch and becomes a wide tube.  Returns (outer part, inner part)."""
    t = (CROTCH - z) / (CROTCH - HEM); e = float(step(0, .55, t)); c, rx, ry = .100 + .006 * t, .096 + .010 * t, .112 + .010 * t; o = np.radians(np.linspace(-125, 125, NH)); i = np.radians(np.linspace(125, 235, NI)); E = lambda a: np.stack([c + rx * np.cos(a), .016 + ry * np.sin(a)], 1); D = half(CROTCH); L = np.stack([np.zeros(NI), np.linspace(D[-1, 1], D[0, 1], NI)], 1)
    A, B = D + (E(o) - D) * e, L + (E(i) - L) * e; A[:, 0] = np.maximum(A[:, 0], .0035); B[:, 0] = np.maximum(B[:, 0], .0035); return A, B


hips = list(np.linspace(TOP, CROTCH, 34)); legs = list(np.linspace(CROTCH, HEM, 27)[1:]); V_, F_, idx = [], [], {}
def vid(key, co):
    if key not in idx: idx[key] = len(V_); V_.append(co)
    return idx[key]


for s_ in (1, -1):
    G = []
    for r, z in enumerate(hips): G.append([vid((0 if i in (0, NH - 1) else s_, r, i), (s_ * x, y, z)) for i, (x, y) in enumerate(half(z))])
    cross = [G[-1][-1]] + [vid((0, "c", j), (0., y, CROTCH - .004 * math.sin(math.pi * j / (NI - 1)))) for j, y in enumerate(np.linspace(half(CROTCH)[-1, 1], half(CROTCH)[0, 1], NI)) if 0 < j < NI - 1] + [G[-1][0]]; f = lambda *q: F_.append(q if s_ > 0 else q[::-1])
    for a_, b_ in zip(G, G[1:]): [f(a_[i], a_[i + 1], b_[i + 1], b_[i]) for i in range(NH - 1)]
    last, inner = G[-1], cross
    for r, z in enumerate(legs):
        A, B = leg(z); o = [vid((s_, "l", r, i), (s_ * x, y, z)) for i, (x, y) in enumerate(A)]; n_ = [o[-1]] + [vid((s_, "i", r, j), (s_ * x, y, z)) for j, (x, y) in enumerate(B) if 0 < j < NI - 1] + [o[0]]
        [f(last[i], last[i + 1], o[i + 1], o[i]) for i in range(NH - 1)]; [f(inner[j], inner[j + 1], n_[j + 1], n_[j]) for j in range(NI - 1)]; last, inner = o, n_
me = bpy.data.meshes.new("shorts"); me.from_pydata([tuple(map(float, v)) for v in V_], [], F_); g = bpy.data.objects.new("new", me); bpy.context.scene.collection.objects.link(g); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); p = points(g)
pin = g.vertex_groups.new(name="pin"); pin.add([int(i) for i in np.flatnonzero(p[:, 2] > .925)], 1, "REPLACE")
p2 = points(old); set_points(old, p2 - normals(old) * .010)        # the hip under the cloth
for o in (skin, old): only(o); bpy.ops.object.modifier_add(type="COLLISION"); o.collision.thickness_outer = .002; o.collision.cloth_friction = 6
only(g); c = g.modifiers.new("cloth", "CLOTH"); s = c.settings; s.quality = 6; s.mass = .18; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 5; s.bending_stiffness = .35; s.tension_damping = s.compression_damping = 6; s.vertex_group_mass = "pin"; s.pin_stiffness = 1; s.air_damping = 3
k = c.collision_settings; k.collision_quality = 3; k.distance_min = .002; k.use_self_collision = True; k.self_distance_min = .0015; sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 60; c.point_cache.frame_end = 60
for f in range(1, 61): sc.frame_set(f)
bpy.ops.object.modifier_apply(modifier="cloth"); p = points(g); mid = (np.abs(p[:, 0]) < .006) & (p[:, 2] > CROTCH - .03); p[mid, 0] = 0; set_points(g, p)
b = bmesh.new(); b.from_mesh(g.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().x > 1e-6], context="FACES"); d = bmesh.ops.duplicate(b, geom=b.verts[:] + b.edges[:] + b.faces[:])["geom"]   # the cleaner side on both sides
for v in d:
    if isinstance(v, bmesh.types.BMVert): v.co.x *= -1
bmesh.ops.reverse_faces(b, faces=[f for f in d if isinstance(f, bmesh.types.BMFace)]); bmesh.ops.remove_doubles(b, verts=[v for v in b.verts if abs(v.co.x) < 1e-5], dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(g.data); b.free(); m = g.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; bpy.ops.object.modifier_apply(modifier="s"); p = points(g); z = p[:, 2]; n_ = normals(g); a = np.arctan2(p[:, 1] - .01, p[:, 0])
band = step(.9155, .919, z); p = p + n_ * (.0012 * band + .0005 * np.sin(a * 84) * band + .0007 * np.sin(a * 42 + 1) * np.exp(-((z - .90) / .013) ** 2))[:, None]; set_points(g, p)
m = g.modifiers.new("t", "SOLIDIFY"); m.thickness = .0018; m.offset = -1; m.use_rim = True; only(g); bpy.ops.object.modifier_apply(modifier="t"); reduce(g, 16000); smooth(g, 60); p = points(g); z = p[:, 2]
tone = .5 + .5 * noise(p, 45, 3); col = mix("#5f7480", "#6d828e", tone); side = np.exp(-((p[:, 1] - .016) / .0085) ** 8) * (np.abs(p[:, 0]) > .13) * (z < .915); col = mix(col, "#e9eef0", side * .9); col = mix(col, "#24363f", step(.9155, .917, z))
g.data.materials.clear(); g.data.materials.append(material("cloth", "#dfe4e6", rough=.9)); skin.data.materials.append(material("skin", "#6a4632", rough=.6)); old.hide_render = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); sc.cycles.samples = 128; sc.cycles.use_denoising = False; lc = g.data.color_attributes.new("light", "FLOAT_COLOR", "POINT"); g.data.color_attributes.active_color = lc; only(g); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS")
L = np.empty(len(p) * 4, "f4"); g.data.color_attributes["light"].data.foreach_get("color", L); L = np.clip(L.reshape(-1, 4)[:, :3].mean(1) * 1.2, .14, 1) ** 1.25; c2 = lin(np.clip(col, 0, 1)) * L[:, None]; g.data.color_attributes.remove(g.data.color_attributes["light"])
A = g.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); A.data.foreach_set("color", np.c_[np.sqrt(np.clip(c2, 0, 1)), np.clip(z / 1.641, 0, 1)].astype("f4").ravel()); g.data.color_attributes.active_color = A
if len(sys.argv) > 3: picture(sys.argv[3], [g], 700, 20, 8, 4, shadow=False, size=(800, 800))
bpy.data.objects.remove(old); g.name = g.data.name = "shorts"
while g.data.uv_layers: g.data.uv_layers.remove(g.data.uv_layers[0])
print([(a.name, a.domain, a.data_type) for a in g.data.color_attributes], g.data.color_attributes.render_color_index, g.data.color_attributes.active_color_index); g.data.color_attributes.render_color_index = 0; only(g); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_yup=True, export_animations=False); print("OK shorts", len(g.data.polygons), box(g))
