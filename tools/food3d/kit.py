"""Helpers that turn real food scans into light models for the web page.  Runs inside Blender's Python (pip install bpy==5.0.1).

Units while building: 1 = 1 cm.  The exported .glb uses 1 = 10 cm, so every food keeps its true size next to the others.
Every model is made of: body (the food, soft shadows already in its vertex colours), glass (optional) and shadow (the shadow on the table).
"""
import bpy, bmesh, hashlib, json, math, os, random, sys, tempfile
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("FOOD_SRC", f"{HERE}/src")                 # folder with the downloaded scans, see README.md
TMP = os.environ.get("FOOD_TMP", f"{tempfile.gettempdir()}/food3d")
os.makedirs(TMP, exist_ok=True)
V, rad = Vector, math.radians
used = {}                                                       # every source used by the food being built
MANIFEST = json.load(open(f"{HERE}/sources.json", encoding="utf8"))
RECIPES = {}                                                    # food id -> (recipe, camera)


def food(*ids, **view):
    def d(f):
        for i in ids: RECIPES[i] = (f, view)
        return f
    return d


hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)


# ------------------------------------------------------------ scene
def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    used.clear(); random.seed(seed); np.random.seed(seed)
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.unit_settings.scale_length = .01
    return s


def only(*objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def bake_transform(o):
    bpy.context.view_layer.update()
    if o.data.users > 1: o.data = o.data.copy()
    o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); return o


def join(objs, name="body"):
    objs = [o for o in objs if o]
    for o in objs:
        bake_transform(o); u = o.data.uv_layers          # one picture map with one name, otherwise joined foods lose their picture
        if not u: u.new(name="UVMap")
        main = next((x for x in u if x.active_render), u[0]).name
        for n in [x.name for x in u if x.name != main]: u.remove(u[n])
        u[0].name = "UVMap"
    if any("tint" in o.data.color_attributes for o in objs):
        for o in objs:
            if "tint" not in o.data.color_attributes: t = o.data.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); t.data.foreach_set("color", np.ones(len(o.data.vertices) * 4, "f4"))
    if len(objs) > 1: only(*objs); bpy.ops.object.join()
    o = objs[0]; o.name = name; o.data.name = name; return o


def points(o): a = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def set_points(o, p): o.data.vertices.foreach_set("co", np.asarray(p, "f4").ravel()); o.data.update()
def box(o): p = points(o); return p.min(0), p.max(0)


def place(o, x=0, y=0, z=0, rot=(0, 0, 0), scale=1):
    """Turns (degrees) and scales a model around its middle, then stands it on the table at x, y."""
    lo, hi = box(o); c = V(((lo + hi) / 2).tolist())
    o.data.transform(Matrix.Translation(-c)); o.data.transform(Matrix.Scale(scale, 4)); o.data.transform(Euler([rad(r) for r in rot]).to_matrix().to_4x4())
    lo, hi = box(o); o.data.transform(Matrix.Translation(V((x, y, z - float(lo[2]))))); return o


def copy(o, **kw):
    n = o.copy(); n.data = o.data.copy(); bpy.context.scene.collection.objects.link(n); return place(n, **kw) if kw else n


# ------------------------------------------------------------ materials and pictures
def image(name, rgb, alpha=None):
    """numpy picture (rows from the bottom, 0..1, sRGB) to a Blender image."""
    h, w = rgb.shape[:2]; a = np.ones((h, w, 4), "f4"); a[..., :3] = np.clip(rgb, 0, 1)
    if alpha is not None: a[..., 3] = alpha
    im = bpy.data.images.new(name, w, h, alpha=alpha is not None); im.pixels.foreach_set(a.ravel()); im.update()
    f = f"{TMP}/{name}_{os.getpid()}_{random.randrange(10 ** 9)}.png"; im.filepath_raw = f; im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im); im = bpy.data.images.load(f); im.name = name; return im


def pixels(im): a = np.empty(im.size[0] * im.size[1] * 4, "f4"); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)


def material(name, color=(1, 1, 1), img=None, rough=.6, normal=None, nscale=1., bump=0., metal=0., alpha=False, glass=False, ior=1.45, sss=0., coat=0., tint=True, lit=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    if isinstance(color, str): color = hexc(color)
    col = (*[float(x) for x in lin(color)], 1); b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .12
    out = None
    if img:
        t = n.new("ShaderNodeTexImage"); t.image = img; out = t.outputs["Color"]; t.extension = "REPEAT"
        if alpha: l.new(t.outputs["Alpha"], b.inputs["Alpha"]); m.blend_method = "CLIP" if hasattr(m, "blend_method") else m.blend_method
        l.new(out, b.inputs["Base Color"])
    if normal:
        t = n.new("ShaderNodeTexImage"); t.image = normal; normal.colorspace_settings.name = "Non-Color"; k = n.new("ShaderNodeNormalMap"); k.inputs["Strength"].default_value = nscale
        l.new(t.outputs["Color"], k.inputs["Color"]); l.new(k.outputs["Normal"], b.inputs["Normal"])
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.5, .25, .12); b.inputs["Subsurface Scale"].default_value = .4
    if glass: b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = ior
    m["bump"] = bump; m["tint"] = tint; m["glass"] = bool(glass); m["sheen"] = coat; m["lit"] = lit
    return m


def find_image(m, socket="Base Color"):
    b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
    todo = [b.inputs[socket]] if b else []
    while todo:
        s = todo.pop(0)
        for k in s.links:
            if k.from_node.type == "TEX_IMAGE" and k.from_node.image: return k.from_node.image
            todo += list(k.from_node.inputs)
    if socket == "Base Color" and m and m.use_nodes:            # scans without lighting information keep their picture somewhere else
        t = [x for x in m.node_tree.nodes if x.type == "TEX_IMAGE" and x.image and "normal" not in x.image.name.lower()]
        if t: return t[0].image
    return None


def fill_gaps(o, slot, im):
    """Paints the unused parts of a picture map with the nearest used colour: no dark seams on the simplified model."""
    from PIL import Image, ImageDraw
    from scipy import ndimage
    w, h = im.size; me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); tl = np.empty(nt * 3, "i4"); me.loop_triangles.foreach_get("loops", tl); mi = np.empty(nt, "i4"); me.loop_triangles.foreach_get("material_index", mi)
    uv = np.empty(len(me.loops) * 2, "f4"); me.uv_layers[0].data.foreach_get("uv", uv); t = uv.reshape(-1, 2)[tl].reshape(-1, 3, 2)[mi == slot]
    if not len(t) or t.min() < -.01 or t.max() > 1.01: return im
    M = Image.new("L", (w, h)); d = ImageDraw.Draw(M)
    for q in (t * (w, h)): d.polygon([tuple(p) for p in q.tolist()], fill=255)
    m = ndimage.binary_erosion(np.asarray(M) > 0, iterations=1, border_value=1)
    if m.mean() > .995 or m.mean() < .02: return im
    i = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True); a = pixels(im)[..., :3]; return image("f_" + im.name[:20], a[i[0], i[1]])


def rebake(high, faces, tex, rough, bump, coat, sss, name, crumbs=.004):
    """New light model with its own clean picture map; colour and fine relief are copied from the full-resolution scan."""
    s = bpy.context.scene; low = high.copy(); low.data = high.data.copy(); s.collection.objects.link(low); only(low); b = bmesh.new(); b.from_mesh(low.data); ext = float((box(low)[1] - box(low)[0]).max()); bmesh.ops.remove_doubles(b, verts=b.verts, dist=ext * 2e-4); b.to_mesh(low.data); b.free()
    if low.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    reduce(low, faces); crumbs and drop_small(low, crumbs); smooth(low); low.data.materials.clear()
    while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])
    low.data.uv_layers.new(name="UVMap"); only(low); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=rad(62), island_margin=.0025, area_weight=.2); bpy.ops.object.mode_set(mode="OBJECT")
    for m in high.data.materials:                                # colour only, no light
        n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]; e = n.new("ShaderNodeEmission"); q = p.inputs["Base Color"]
        if q.links: l.new(q.links[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = q.default_value
        l.new(e.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0])
    t = bpy.data.materials.new("bake"); t.use_nodes = True; low.data.materials.append(t); out = []; s.cycles.samples = 4; s.cycles.use_denoising = False; bk = s.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = ext * .012; bk.max_ray_distance = ext * .035; bk.margin = 10; bk.target = "IMAGE_TEXTURES"
    for kind, px in (("EMIT", tex), ("NORMAL", min(tex, 1024))):
        im = bpy.data.images.new(f"{name}_{kind}", px, px, alpha=True, float_buffer=kind == "NORMAL"); im.colorspace_settings.name = "Non-Color" if kind == "NORMAL" else "sRGB"; im.generated_color = (.5, .5, 1, 0) if kind == "NORMAL" else (0, 0, 0, 0)
        nd = t.node_tree.nodes.new("ShaderNodeTexImage"); nd.image = im; t.node_tree.nodes.active = nd; only(low); high.select_set(True); bpy.context.view_layer.objects.active = low
        if kind == "NORMAL":                                     # the relief needs real shading again
            for m in high.data.materials: l = m.node_tree.links; l.new(m.node_tree.nodes["Principled BSDF"].outputs[0], next(x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL").inputs[0])
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=ext * .012, max_ray_distance=ext * .035, margin=10); out.append(im)
    bk.use_selected_to_active = False; from scipy import ndimage
    def full(im):                                                # places that no ray reached take the colour beside them
        a = pixels(im); ok = a[..., 3] > .5; i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); return a[i[0], i[1], :3]
    col = image(name + "_c", full(out[0])); nor = image(name + "_n", full(out[1])); low.data.materials.clear(); low.data.materials.append(material(name, img=col, rough=rough, bump=bump, normal=nor, coat=coat, sss=sss)); bpy.data.objects.remove(high); low.name = name; return low


def shrink(im, size, grade=None):
    if im is None or not im.size[0]: return None
    im = im.copy(); k = size / max(im.size)
    if k < 1: im.scale(max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k)))
    a = pixels(im); rgb = a[..., :3]
    if im.colorspace_settings.name != "Non-Color" and im.is_float: rgb = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * np.maximum(rgb, 1e-6) ** (1 / 2.4) - .055)
    if grade: rgb = grade(rgb)
    al = a[..., 3]; return image("t_" + im.name.split(".")[0][:24], rgb, al if al.min() < .98 else None)


# ready colour corrections for the scans
def levels(gain=1., gamma=1., sat=1., warm=0., tint=(1, 1, 1), black=0.):
    def f(c):
        c = np.clip((c - black) / (1 - black), 0, 1) ** (1 / gamma) * gain * np.array(tint); g = (c * (.3, .59, .11)).sum(-1, keepdims=True); c = g + (c - g) * sat
        return np.clip(c * np.array([1 + warm, 1, 1 - warm]), 0, 1)
    return f


# ------------------------------------------------------------ scans
def load(path, name=None):
    before = set(bpy.data.objects)
    if path.endswith(".usd"): bpy.ops.wm.usd_import(filepath=path)
    else: bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == "MESH" and len(o.data.polygons)]
    bpy.context.view_layer.update()
    for o in ms: o.hide_set(False); bake_transform(o)
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    o = join(ms, name or os.path.basename(path)); return o


def scan(name, size, faces=12000, tex=1024, rough=.55, bump=.6, grade=None, keep=None, normal=True, parts=None, coat=0., rot=None, sss=0., bake=None, crumbs=.004):
    """A real scan.  size = its longest side in cm.  name: apple_048 (OmniObject3D), ph:lemon (Poly Haven) or a name of objaverse_manifest.json.
    keep(points) -> bool picks the part of the scan to keep, in the scan's own units scaled to size."""
    if name.startswith("ph:"):
        i = name[3:]; o = load(f"{SRC}/ph/{i}/{i}.gltf", i); used[i] = dict(name=i.replace("_", " "), by="Poly Haven", licence="CC0", url=f"https://polyhaven.com/a/{i}")
    elif name in MANIFEST:
        o = load(f"{SRC}/glb/{name}.glb", name); x = MANIFEST[name]; used[name] = dict(name=x["name"], by=x["by"], licence={"by": "CC BY 4.0", "cc0": "CC0", "by-sa": "CC BY-SA 4.0"}[x["licence"]], url=x["url"])
    else:
        o = load(f"{SRC}/omni/{name}/Object.usd", name); used["OmniObject3D"] = dict(name="OmniObject3D", by="Tong Wu et al.", licence="CC BY 4.0", url="https://omniobject3d.github.io")
    if parts: parts(o)
    me = o.data
    if rot: me.transform(Euler([rad(r) for r in rot]).to_matrix().to_4x4())
    lo, hi = box(o); k = size / float((hi - lo).max()); me.transform(Matrix.Translation(V((-(lo + hi) / 2).tolist()))); me.transform(Matrix.Scale(k, 4))
    if keep: cut(o, keep)
    if me.has_custom_normals: only(o); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    outward(o)
    u = me.uv_layers
    if u:
        main = next((x for x in u if x.active_render), u[0]).name
        for n in [x.name for x in u if x.name != main]: u.remove(u[n])
    heavy = bake if bake is not None else sum(len(p.vertices) - 2 for p in me.polygons) > 60000
    for m_i, m in enumerate(list(me.materials)):
        im = find_image(m); b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
        c = tuple(b.inputs["Base Color"].default_value)[:3] if b else (.8, .8, .8); nm = find_image(m, "Normal") if normal else None
        srgb = tuple(float(x) for x in np.where(np.array(c) <= .0031308, np.array(c) * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055))
        if grade and not im: srgb = tuple(float(x) for x in grade(np.array(srgb)))
        pic = shrink(im, 4096 if heavy else tex, grade) if im else None
        if pic and not heavy and not name.startswith("ph:") and pic.channels < 4: pic = fill_gaps(o, m_i, pic)
        me.materials[m_i] = material(f"{name.replace(':', '_')}_{m_i}", srgb, pic, rough=rough, bump=bump, normal=shrink(nm, min(tex, 1024)) if nm else None, coat=coat, sss=sss)
    if not me.materials: me.materials.append(material(name, rough=rough))
    if heavy: smooth(o); return rebake(o, faces, tex, rough, bump, coat, sss, name.replace(":", "_"), crumbs)
    reduce(o, faces); smooth(o); return o


def outward(o):
    """Turns pieces of a scan the right way round when they were saved inside out (they would look black)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    me = o.data; me.calc_loop_triangles(); t, f = np.empty(len(me.loop_triangles) * 3, "i4"), np.empty(len(me.loop_triangles), "i4"); me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("polygon_index", f)
    u, w = np.unique(points(o).round(4), axis=0, return_inverse=True); q = w.ravel()[t].reshape(-1, 3); n, lab = connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(len(u),) * 2), False)
    l = lab[q[:, 0]]; a, b, c = (u[q[:, i]].astype("f8") for i in range(3)); area = np.bincount(l, np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2, n); num = np.maximum(np.bincount(l, minlength=n), 1); mid = np.stack([np.bincount(l, (a + b + c)[:, i] / 3, n) / num for i in range(3)], 1)[l]
    vol = np.bincount(l, np.einsum("ij,ij->i", a - mid, np.cross(b - mid, c - mid)) / 6, n); wrong = (vol < -.03 * np.maximum(area, 1e-9) ** 1.5) & (area > area.sum() * .01); faces = set(f[wrong[l]].tolist())
    if faces: bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in faces]); bm.to_mesh(me); bm.free(); me.update()
    return o


def relax(o, steps=8):
    """Takes the small bumps of a scanner off a smooth fruit; the size stays the same."""
    size = np.ptp(points(o), axis=0); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    for _ in range(steps): bmesh.ops.smooth_vert(b, verts=b.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    b.to_mesh(o.data); b.free(); o.data.transform(Matrix.Diagonal((*[float(x) for x in size / np.maximum(np.ptp(points(o), axis=0), 1e-6)], 1))); o.data.update(); return smooth(o)


def cut(o, keep):
    """Keeps the faces whose three corners pass keep(points)."""
    ok = np.asarray(keep(points(o)), bool); b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[v for v in b.verts if not ok[v.index]], context="VERTS"); b.to_mesh(o.data); b.free(); o.data.update(); return o


def halve(o, lift=0.):
    """Cuts a fruit (long side along x) through the middle; keeps the lower half.  Returns (half, outline of the cut, its middle)."""
    lo, hi = box(o); z = float(lo[2] + hi[2]) / 2 + lift; b = bmesh.new(); b.from_mesh(o.data); r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=True); p = np.array([v.co[:] for v in r["geom_cut"] if isinstance(v, bmesh.types.BMVert)]); b.to_mesh(o.data); b.free(); o.data.update()
    mid = (p.min(0) + p.max(0)) / 2; a = np.arctan2(p[:, 1] - mid[1], p[:, 0] - mid[0]); d = np.hypot(p[:, 0] - mid[0], p[:, 1] - mid[1]); n = 72; t = np.arange(n) / n * 2 * np.pi; R = np.array([d[np.abs((a - q + np.pi) % (2 * np.pi) - np.pi) < .09].max(initial=0) for q in t]); R = np.where(R > 0, R, np.median(d)); R = np.convolve(np.r_[R[-2:], R, R[:2]], [.1, .2, .4, .2, .1], "valid"); return o, np.stack([mid[0] + R * np.cos(t), mid[1] + R * np.sin(t), np.full(n, z)], 1), mid


def cap(rim, mid, depth, color, px=512, **mat):
    """The cut face of a fruit: depth(q) and color(q, noise) go from the middle (0) to the skin (1)."""
    q = np.r_[np.linspace(0, .95, 24), 1]; P = np.stack([mid + (rim - mid) * k + np.array([0, 0, 1.]) * float(depth(k)) for k in q]); yy, xx = np.mgrid[0:px // 2, 0:px]; t = xx / px * 2 * np.pi; v = yy / (px // 2 - 1); n = noise(np.stack([np.cos(t) * v * 4, np.sin(t) * v * 4, v * 2], -1), 1.6, 4) * .5 + .5
    return grid("cap", P, True, [material("cut_face", img=image("cut_face", color(v, n)), **mat)])


def drop_small(o, share=.02):
    """Removes loose crumbs of a scan: every island smaller than a share of the biggest one."""
    b = bmesh.new(); b.from_mesh(o.data); seen, groups = set(), []
    for v in b.verts:
        if v in seen: continue
        g, st = [], [v]; seen.add(v)
        while st:
            a = st.pop(); g.append(a)
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); st.append(w)
        groups.append(g)
    big = max(map(len, groups)); bmesh.ops.delete(b, geom=[v for g in groups if len(g) < big * share for v in g], context="VERTS"); b.to_mesh(o.data); b.free(); return o


def reduce(o, faces):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > faces:
        only(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = faces / n; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
    return o


def smooth(o, angle=None):
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    if angle: only(o); bpy.ops.object.shade_smooth_by_angle(angle=rad(angle), keep_sharp_edges=True)
    o.data.update(); return o


# ------------------------------------------------------------ noise
_P = np.random.default_rng(7).permutation(256); _P = np.r_[_P, _P, _P]; _G = np.random.default_rng(8).normal(size=(256, 3)); _G /= np.linalg.norm(_G, axis=1)[:, None]


def noise(p, f=1., oct=4, gain=.5, seed=0):
    """Smooth 3D noise in -1..1 at the points p (..., 3)."""
    p = np.asarray(p, "f8") * f + seed * 17.31; out, amp, tot = np.zeros(p.shape[:-1]), 1., 0.
    for _ in range(oct):
        i = np.floor(p).astype(int); d = p - i; u = d * d * d * (d * (d * 6 - 15) + 10); r = 0
        for c in range(8):
            o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); j = (i + o) & 255; g = _G[_P[_P[_P[j[..., 0]] + j[..., 1]] + j[..., 2]] & 255]
            r = r + np.prod(np.where(o, u, 1 - u), -1) * ((d - o) * g).sum(-1)
        out += amp * r * 1.6; tot += amp; amp *= gain; p = p * 2.03 + 5.1
    return np.clip(out / tot * 1.5, -1, 1)


def cells(p, f=1., seed=0):
    """Distance to the nearest random point (0..~1): lumps, pores, crystals."""
    p = np.asarray(p, "f8") * f + seed * 9.7; i = np.floor(p).astype(int); best = np.full(p.shape[:-1], 9.)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                j = i + (x, y, z); k = j & 255; h = _P[_P[_P[k[..., 0]] + k[..., 1]] + k[..., 2]] & 255
                q = j + _G[h] * .35 + .5; best = np.minimum(best, ((p - q) ** 2).sum(-1))
    return np.sqrt(best)


step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x) - a) / (b - a), 0, 1))
def mix(a, b, t): a, b = (hexc(x) if isinstance(x, str) else np.asarray(x) for x in (a, b)); return a + (b - a) * np.asarray(t)[..., None]


# ------------------------------------------------------------ shapes
def grid(name, P, closed=True, mats=(), uv=None, poles=True):
    """Mesh from points P[row, column, 3]; columns go round, rows go from one end to the other."""
    nv, nu = P.shape[:2]; me = bpy.data.meshes.new(name); vs = P.reshape(-1, 3).copy(); idx = np.arange(nv * nu).reshape(nv, nu); f, t = [], []
    for r in range(nv - 1):
        for c in range(nu if closed else nu - 1):
            d = (c + 1) % nu; q = (idx[r, c], idx[r, d], idx[r + 1, d], idx[r + 1, c]); w = ((c / nu, r / (nv - 1)), ((c + 1) / nu, r / (nv - 1)), ((c + 1) / nu, (r + 1) / (nv - 1)), (c / nu, (r + 1) / (nv - 1)))
            if not closed: w = tuple((a * nu / (nu - 1), b) for a, b in w)
            f.append(q); t.append(w)
    me.from_pydata(vs.tolist(), [], [tuple(int(x) for x in q) for q in f]); L = me.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", np.array(t, "f4").ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    return smooth(o)


def surf(name, f, nu=20, nv=12, mat=None):
    """Closed shape from f(u, v) -> points, u goes round (0..1), v from end to end (0..1)."""
    v, u = np.meshgrid(np.linspace(0, 1, nv), np.arange(nu) / nu, indexing="ij"); return grid(name, np.stack(f(u, v), -1), True, [mat] if mat else ())


def paint(f, color, w=256, h=128):
    """Colour picture of a surf() shape: color(points, u, v) -> rgb."""
    v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij"); return color(np.stack(f(u, v), -1), u, v)


def lathe(name, profile, seg=64, mat=None, wobble=0.):
    """Turned shape (bowl, glass, plate) from [(radius, height), ...]; runs along the inside and the outside."""
    p = np.array(profile, "f8"); a = np.arange(seg) / seg * 2 * np.pi; r = p[:, :1] * (1 + wobble * np.sin(a * 3 + 1)[None] + wobble * .6 * np.sin(a * 5)[None])
    return grid(name, np.stack([r * np.cos(a), r * np.sin(a), np.repeat(p[:, 1:], seg, 1)], -1), True, [mat] if mat else ())


def disc(name, f, r, color, px=512, nr=34, na=88, normal=None, **mat):
    """Surface of a food in a bowl: height f(points) over a round area, with a picture seen from above."""
    a = np.arange(na) / na * 2 * np.pi; q = np.linspace(0, 1, nr) ** .9; x, y = np.outer(q * r, np.cos(a)), np.outer(q * r, np.sin(a)); z = f(np.stack([x, y, x * 0], -1)); z = z * 1.; z[0] = z[0].mean()
    yy, xx = np.mgrid[-1:1:px * 1j, -1:1:px * 1j] * r * 1.02; pp = np.stack([xx, yy, xx * 0], -1); m = material(name, img=image(name, color(pp)), normal=image(name + "_n", normal_map(normal(pp))) if normal else None, **mat)
    o = grid(name, np.stack([x, y, z], -1), True, [m]); co = points(o); me = o.data; L = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", L); me.uv_layers[0].data.foreach_set("uv", (co[L][:, :2] / (2.04 * r) + .5).astype("f4").ravel()); return o


def normal_map(h, k=6.):
    gy, gx = np.gradient(h); n = np.stack([-gx * k, -gy * k, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def curve(pts, n):
    """Smooth line through points, n even steps."""
    p = np.array(pts, "f8"); q = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; out = []
    for i in range(len(p) - 1):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.r_[np.concatenate(out), p[-1:]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, out[:, k]) for k in range(out.shape[1])], 1)


# ------------------------------------------------------------ physics
def physics(moving, solid=(), frames=150, drop=-600, friction=.55, bounce=.05, damp=.12, shape="CONVEX_HULL", margin=.01, floor=True, warp=None):
    """Lets the objects fall and come to rest like real ones."""
    s = bpy.context.scene; s.gravity = (0, 0, drop); s.frame_start, s.frame_end = 1, frames; s.render.fps = 60
    if s.rigidbody_world is None: bpy.ops.rigidbody.world_add()
    w = s.rigidbody_world; w.collection = w.collection or bpy.data.collections.new("rb"); w.substeps_per_frame = 10; w.solver_iterations = 16; w.point_cache.frame_start, w.point_cache.frame_end = 1, frames
    g = []
    if floor: bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -1)); f = bpy.context.object; f.scale = (200, 200, 2); g.append(f)
    for o in list(g) + list(solid) + list(moving):
        w.collection.objects.link(o) if o.name not in w.collection.objects else None
        if o.rigid_body is None: only(o); bpy.ops.rigidbody.object_add()
        r = o.rigid_body; act = o in moving; r.type = "ACTIVE" if act else "PASSIVE"; r.collision_shape = shape if act else ("BOX" if o in g else "MESH"); r.mesh_source = "BASE"; r.friction, r.restitution = friction, bounce
        r.use_margin, r.collision_margin = True, margin; r.linear_damping, r.angular_damping = damp, damp * 2
    for i in range(1, frames + 1): s.frame_set(i)
    d = bpy.context.evaluated_depsgraph_get(); M = [o.evaluated_get(d).matrix_world.copy() for o in moving]
    bpy.ops.rigidbody.world_remove(); s.frame_set(1)
    for o, m in zip(moving, M): o.matrix_world = m
    for o in g: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); return M


def settle(objs, solid=(), **kw):
    """Single foods: physics turns around the middle of each one."""
    for o in objs:
        lo, hi = box(o); c = V(((lo + hi) / 2).tolist()); o.data.transform(Matrix.Translation(-c)); o.matrix_world = Matrix.Translation(c)
    physics(objs, solid, **kw); return [bake_transform(o) for o in objs]


def simple(o, n=26):
    """A few corner points of a piece: enough for the physics and many times faster."""
    p = points(o); i = np.arange(n) + .5; f = np.arccos(1 - 2 * i / n); t = np.pi * (1 + 5 ** .5) * i; d = np.stack([np.cos(t) * np.sin(f), np.sin(t) * np.sin(f), np.cos(f)], 1); q = p[np.unique((p @ d.T).argmax(0))]
    b = bmesh.new(); [b.verts.new(v) for v in q.tolist()]; bmesh.ops.convex_hull(b, input=b.verts[:]); m = bpy.data.meshes.new("hull"); b.to_mesh(m); b.free(); return m


def pour(kinds, count, container=None, r=3.5, z=9, gap=None, solid=(), spill=0, spill_r=(8, 11), frames=130, keep_r=None, tint=.12, ball=False, **kw):
    """Pours many pieces into a bowl (or on the table), removes the ones nobody can see and joins the rest."""
    size = max(float((box(k)[1] - box(k)[0]).max()) for k in kinds); gap = gap or size * 1.04; items = []; n = max(1, int(r / gap)); xy = [(i * gap, j * gap) for i in range(-n, n + 1) for j in range(-n, n + 1) if math.hypot(i, j) * gap <= r]; hulls = [simple(k) for k in kinds]; M = []
    for i in range(count + spill):
        if i < count: x, y = xy[i % len(xy)]; at = (x + random.uniform(-.1, .1) * gap, y + random.uniform(-.1, .1) * gap, z + i // len(xy) * gap)
        else: a, d = random.uniform(-2.4, .9), random.uniform(*spill_r); at = (math.cos(a) * d, math.sin(a) * d, size * (1 + (i - count) % 3))
        o = bpy.data.objects.new("p", hulls[i % len(kinds)]); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(V(at)) @ Euler([random.uniform(0, 6.28) for _ in "xyz"]).to_matrix().to_4x4(); items.append(o)
    solid = [x for x in (container, *solid) if x]; key = hashlib.md5(json.dumps([count, r, z, gap, spill, spill_r, frames, ball, sorted(kw.items())] + [np.round(points(o), 3).sum(0).tolist() + [len(o.data.vertices)] for o in list(kinds) + solid]).encode()).hexdigest()[:16]; f = f"{SRC}/cache/{key}.npy"; os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.exists(f):
        for o, m in zip(items, np.load(f)): o.matrix_world = Matrix(m.tolist())
        bpy.context.view_layer.update()
    else: np.save(f, np.array([np.array(m) for m in physics(items, solid, frames=frames, shape="SPHERE" if ball else "CONVEX_HULL", **kw)]))
    for i, o in enumerate(items): o.data = kinds[i % len(kinds)].data
    if keep_r:
        far = [o for o in items if math.hypot(o.matrix_world.translation.x, o.matrix_world.translation.y) > keep_r or o.matrix_world.translation.z < -.5]; items = [o for o in items if o not in far]
        for o in far: bpy.data.objects.remove(o)
    return hide_unseen(items, solid, tint)


def hide_unseen(items, solid=(), tint=.12, low=-8):
    vs, fs, n = [], [], 0
    for o in list(items) + list(solid):
        p = points(o); m = np.array(o.matrix_world); p = p @ m[:3, :3].T + m[:3, 3]; vs.append(p); o.data.calc_loop_triangles(); t = np.empty(len(o.data.loop_triangles) * 3, "i4"); o.data.loop_triangles.foreach_get("vertices", t); fs.append(t.reshape(-1, 3) + n); n += len(p)
    tree = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(fs).tolist()); dirs = []
    for e in (8, 25, 45, 68, 90):
        for a in range(1 if e == 90 else 10): x = rad(a * 36 + e); dirs.append(V((math.cos(rad(e)) * math.cos(x), math.cos(rad(e)) * math.sin(x), math.sin(rad(e)))))
    out = []
    for i, o in enumerate(items):
        p = vs[i]; c = p.mean(0); pick = p[np.linspace(0, len(p) - 1, min(len(p), 14)).astype(int)]; pick = c + (pick - c) * 1.03
        if sum(tree.ray_cast(V(q.tolist()), d)[0] is None for q in pick for d in dirs) >= 9: out.append(o)
        else: bpy.data.objects.remove(o)
    for o in out:
        o.data = o.data.copy(); t = o.data.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); k = 1 + random.uniform(-tint, tint * .5); w = random.uniform(-tint, tint) * .25
        t.data.foreach_set("color", np.tile(np.array([k * (1 + w), k, k * (1 - w), 1], "f4"), len(o.data.vertices)))
    return out


# ------------------------------------------------------------ baking soft shadows
def world(strength=1., hdri=None, turn=0.):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; b = n["Background"]; b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = strength
    if hdri:
        e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(f"{SRC}/hdri/{hdri}.hdr"); l.new(e.outputs[0], b.inputs[0]); m = n.new("ShaderNodeMapping"); c = n.new("ShaderNodeTexCoord"); m.inputs["Rotation"].default_value[2] = rad(turn); l.new(c.outputs["Generated"], m.inputs[0]); l.new(m.outputs[0], e.inputs[0])
    return w


def use_tint(o):
    """The kernel's own shade, for the pictures (the .glb carries it in the vertex colours)."""
    if "tint" not in o.data.color_attributes: return
    for m in o.data.materials:
        if not m.get("tint", True): continue
        n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; s = b.inputs["Base Color"]; a = n.new("ShaderNodeVertexColor"); a.layer_name = "tint"; x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs["Factor"].default_value = 1
        if s.links: l.new(s.links[0].from_socket, x.inputs["A"])
        else: x.inputs["A"].default_value = s.default_value
        l.new(a.outputs["Color"], x.inputs["B"]); l.new(x.outputs["Result"], s)


def soft_shadows(body, glass=None, samples=96, ground=.75, size=256, dark=1.):
    """Light that reaches every point from a white sky, with colour bounced between the foods.  Saved as vertex colours; the table's share becomes the shadow picture."""
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 3; world(1.)
    if glass: glass.hide_render = True
    lo, hi = box(body); w = float(max(hi[0] - lo[0], hi[1] - lo[1])) * 1.0 + 1.1 * min(float(hi[2]), 9) + 2; cx, cy = float(lo[0] + hi[0]) / 2, float(lo[1] + hi[1]) / 2
    bpy.ops.mesh.primitive_plane_add(size=w, location=(cx, cy, -.005)); g = bpy.context.object; g.name = "shadow"; gm = material("ground", (.86, .86, .86), rough=1.); g.data.materials.append(gm)
    gi = bpy.data.images.new("shadow", size, size, float_buffer=True); t = gm.node_tree.nodes.new("ShaderNodeTexImage"); t.image = gi; gm.node_tree.nodes.active = t
    # matt stand-ins: a shiny or clear material must not change the light that is stored
    mats = list(body.data.materials); saved = []
    for m in mats: b = m.node_tree.nodes["Principled BSDF"]; saved.append((b.inputs["Metallic"].default_value, b.inputs["Transmission Weight"].default_value, b.inputs["Subsurface Weight"].default_value)); b.inputs["Metallic"].default_value = 0; b.inputs["Transmission Weight"].default_value = 0; b.inputs["Subsurface Weight"].default_value = 0
    col = body.data.color_attributes.new("light", "FLOAT_COLOR", "POINT"); body.data.color_attributes.active_color = col
    bk = s.render.bake; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; bk.target = "VERTEX_COLORS"
    only(body); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS")
    only(g); bk.target = "IMAGE_TEXTURES"; bk.margin = 0; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="IMAGE_TEXTURES")
    for m, (a, b_, c) in zip(mats, saved): b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = a; b.inputs["Transmission Weight"].default_value = b_; b.inputs["Subsurface Weight"].default_value = c
    a = np.empty(len(body.data.vertices) * 4, "f4"); body.data.color_attributes["light"].data.foreach_get("color", a); a = a.reshape(-1, 4)[:, :3]
    # one gentle smoothing step over the mesh removes the grain
    e = np.empty(len(body.data.edges) * 2, "i4"); body.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); acc, cnt = a * 1.5, np.full(len(a), 1.5)
    for i, j in ((0, 1), (1, 0)): np.add.at(acc, e[:, i], a[e[:, j]]); np.add.at(cnt, e[:, i], 1)
    a = np.clip(acc / cnt[:, None], 0, 1.15) ** dark
    if "tint" in body.data.color_attributes: k = np.empty(len(a) * 4, "f4"); body.data.color_attributes["tint"].data.foreach_get("color", k); a = a * k.reshape(-1, 4)[:, :3]
    px = pixels(gi)[..., :3]; from_edge = np.percentile(px.mean(-1), 97); q = np.clip(px / max(from_edge, 1e-3), 0, 1)
    v, u = np.mgrid[0:size, 0:size] / (size - 1) * 2 - 1; fade = 1 - step(.72, .99, np.maximum(np.hypot(u, v) * .98, 0)); al = np.clip((1 - q.mean(-1)), 0, 1) * fade
    k = np.ones(5) / 5
    for ax in (0, 1): al = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 2, "edge"), k, "valid"), ax, al)
    gi2 = image("shadow", np.full((size, size, 3), (.07, .055, .045)), al); g.data.materials.clear()
    m = bpy.data.materials.new("shadow"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = gi2; l.new(t.outputs[0], b.inputs["Base Color"]); l.new(t.outputs[1], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = 1; g.data.materials.append(m)
    if glass: glass.hide_render = False
    return g, np.clip(a, 0, 1)


def export(path, body, light, shadow, glass=None, info=None):
    """Writes body + glass + shadow as one .glb (1 unit = 10 cm), standing at the origin."""
    lo, hi = box(body); c = V((-(float(lo[0] + hi[0]) / 2), -(float(lo[1] + hi[1]) / 2), 0)); M = Matrix.Scale(.1, 4) @ Matrix.Translation(c); objs = [o for o in (body, glass, shadow) if o]
    for n in [a.name for a in body.data.color_attributes]: body.data.color_attributes.remove(body.data.color_attributes[n])
    a = body.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[light, np.ones(len(light))].astype("f4").ravel()); body.data.color_attributes.active_color = a
    top = float(max(hi[2], box(glass)[1][2] if glass else 0)); w = float(max(hi[0] - lo[0], hi[1] - lo[1]))
    for o in objs: bake_transform(o); o.data.transform(M)
    body["size"] = [round(float(hi[0] - lo[0]) / 10, 3), round(top / 10, 3), round(float(hi[1] - lo[1]) / 10, 3)]
    for o in (body, glass):
        if o:
            for m in o.data.materials:
                m["bump"] = m.get("bump", 0.); m["sheen"] = m.get("sheen", 0.); b = m.node_tree.nodes["Principled BSDF"]
                for s_ in ("Transmission Weight", "Coat Weight", "Subsurface Weight"): b.inputs[s_].default_value = 0
    for k, x in (info or {}).items(): body[k] = x
    only(*objs); bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_image_format="AUTO", export_yup=True, export_animations=False, export_cameras=False, export_lights=False, export_tangents=False)
    return w


# ------------------------------------------------------------ pictures
VIEW = ("Khronos PBR Neutral", "None")   # the same tone curve as NeutralToneMapping in three.js


def picture(path, objs, px=900, spp=96, az=0., el=24., lens=85, margin=1.1, shadow=True, exposure=0., hdri="studio_small_09", size=None):
    """A path-traced photograph with a clear background and a soft shadow."""
    s = bpy.context.scene; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; clear = any(o.name == 'glass' for o in objs); s.cycles.max_bounces = 28 if clear else 4; s.cycles.diffuse_bounces = 3; s.cycles.transmission_bounces = s.cycles.transparent_max_bounces = s.cycles.glossy_bounces = 28 if clear else 8; s.render.film_transparent = True; s.cycles.film_transparent_glass = True; s.cycles.film_transparent_roughness = .2
    w, h = size or (px, px); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.view_settings.exposure = exposure
    try: s.view_settings.view_transform = VIEW[0]; s.view_settings.look = VIEW[1]
    except TypeError as e: print("view", e)
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    world(.85, hdri, 40); lo = np.min([box(o)[0] for o in objs], 0); hi = np.max([box(o)[1] for o in objs], 0); c = (lo + hi) / 2; R = float(np.linalg.norm(hi - lo)) / 2
    def lamp(at, energy, size_, color=(1, 1, 1)):
        d = bpy.data.lights.new("l", "AREA"); d.energy = energy * R * R * 9; d.size = size_ * R; d.color = color; o = bpy.data.objects.new("l", d); s.collection.objects.link(o); o.location = V(c.tolist()) + V(at) * R; o.rotation_euler = (V(c.tolist()) - o.location).to_track_quat("-Z", "Y").to_euler(); return o
    lamps = [lamp((-1.9, .9, 3.3), 10.5, 3., (1, .975, .94)), lamp((-2.6, -2.2, 1.5), 2.2, 1.6), lamp((2.9, -.6, 1.8), 1.3, 2.4, (.95, .98, 1))]
    g = None
    if shadow: bpy.ops.mesh.primitive_plane_add(size=R * 30, location=(float(c[0]), float(c[1]), -.004)); g = bpy.context.object; g.is_shadow_catcher = True; g.data.materials.append(material("floor", (.8, .8, .8), rough=.9))
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = lens; cam.data.clip_end = 1e5; cam.data.sensor_width = 36
    d = V((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))); q = (-d).to_track_quat("-Z", "Y"); cam.rotation_euler = q.to_euler(); P = np.concatenate([points(o) for o in objs]); B = np.array(q.to_matrix()); L = (P - c) @ B
    t = 18 / lens; asp = h / w; dist = max((np.abs(L[:, 0] - (L[:, 0].max() + L[:, 0].min()) / 2) / t + L[:, 2]).max(), (np.abs(L[:, 1] - (L[:, 1].max() + L[:, 1].min()) / 2) / (t * asp) + L[:, 2]).max()) * margin
    off = B @ np.array([(L[:, 0].max() + L[:, 0].min()) / 2, (L[:, 1].max() + L[:, 1].min()) / 2, 0]); cam.location = V((c + off).tolist()) + d * float(dist)
    deep = [(m, m.node_tree.nodes["Principled BSDF"].inputs) for o in objs for m in o.data.materials if m.get("glass") and m.get("lit", 0) > .2]  # oil and honey glow when light goes through them; a clear background would make them grey
    for m, b in deep: b["Transmission Weight"].default_value = .4; b["Emission Color"].default_value = b["Base Color"].default_value[:]; b["Emission Strength"].default_value = m["lit"] * .8
    s.render.filepath = path; bpy.ops.render.render(write_still=True); fade_shadow(path)
    for m, b in deep: b["Transmission Weight"].default_value = 1; b["Emission Strength"].default_value = 0
    for o in lamps + [cam] + ([g] if g else []): bpy.data.objects.remove(o)


def fade_shadow(path, strength=.8, edge=.16):
    """The shadow gets weaker towards the border of the picture, so it never ends in a straight line."""
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGBA")).astype("f4") / 255; h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(x / w, 1 - x / w), np.minimum(y / h, 1 - y / h)); f = step(0, edge, d) * strength
    food = np.maximum(np.clip(a[..., :3].max(-1) / .05, 0, 1), step(.97, .995, a[..., 3])); al = a[..., 3] * (food + (1 - food) * f); al[al < .012] = 0; a[..., 3] = al; Image.fromarray((a * 255 + .5).astype("u1")).save(path)
