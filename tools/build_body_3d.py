"""Step 2 of the 3D body: turns the simplified scans into the detailed, coloured models of the assistant's 3D view.

Sources: BodyParts3D, (c) The Database Center for Life Science, CC BY-SA 2.1 Japan  (skin, skeleton, muscles, vessels, heart, lungs, liver, stomach)
         Human Reference Atlas 3D organs, HuBMAP / Visible Human Project, CC BY 4.0  (brain, eye, kidney, intestines)
Usage  : python build_body_3d.py <mesh folder of fetch_anatomy.py> <HRA .glb folder> <selection.json> <output folder> part [part ...]
Needs  : pip install trimesh fast-simplification scipy

Every vertex stores colour + baked shadow (COLOR_0.rgb) and one number for the animation (COLOR_0.a):
the way along a vessel or the gut, the position along a muscle, or the height in the body. _aux holds the direction across a muscle.
"""
import json, os, re, struct, sys
import numpy as np, trimesh, fast_simplification
from scipy import ndimage, sparse
from scipy.sparse import csgraph

LITE = .45  # size of the second set of models, for computers that draw 3D without a graphics card
rng = np.random.default_rng(4)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]


# ------------------------------------------------------------ geometry
def clean(v, f, tol=1e-5):
    v, i = np.unique(np.round(np.asarray(v, "f8") / tol).astype("i8"), axis=0, return_inverse=True)
    f = i.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return keep(v * tol, f, np.ones(len(f), bool))


def keep(v, f, ok):
    f = f[ok]; u, i = np.unique(f, return_inverse=True)
    return v[u], i.reshape(-1, 3)


def reduce(v, f, n):
    if len(f) <= n: return v, f
    for agg in (4, 6, 8):  # some scans resist gentle simplification
        v2, f2 = fast_simplification.simplify((v * 1000).astype("f4"), f.astype("i4"), target_count=int(n), agg=agg)
        if len(f2) < n * 1.15: break
    return clean(v2 / 1000., f2)


def links(f, n):
    e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]
    a = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
    a = a + a.T; a.data[:] = 1
    return a


def exposed(v, f, above, cell=.0025):
    """Above a height, keeps triangles that see daylight straight ahead, sideways or upwards; surfaces inside the throat do not."""
    t = v[f]; m = t.mean(1); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
    lo = v.min(0) - 6 * cell; g = np.zeros(np.ceil((v.max(0) - lo) / cell).astype(int) + 7, bool)
    for a in np.linspace(0, 1, 9):
        for b in np.linspace(0, 1 - a, 9): g[tuple(((t[:, 0] * (1 - a - b) + t[:, 1] * a + t[:, 2] * b - lo) / cell).astype(int).T)] = True
    i, ok = ((m - lo) / cell).astype(int), m[:, 1] < above
    for ax in range(3):
        for s in (1, -1):
            c = np.cumsum(np.flip(g, ax) if s > 0 else g, ax, dtype="i4"); c = np.flip(c, ax) if s > 0 else c; j = i.copy(); j[:, ax] = np.clip(j[:, ax] + 4 * s, 0, g.shape[ax] - 1)
            ok |= (n[:, ax] * s > .12) & (c[tuple(j.T)] == 0)
    return keep(v, f, ok)


def biggest(v, f):
    """Drops loose crumbs."""
    _, lab = csgraph.connected_components(links(f, len(v)), False); k = np.bincount(lab[f[:, 0]]); return keep(v, f, k[lab[f[:, 0]]] > .02 * len(f))


def relax(v, f, rounds=6, lam=.5, mu=-.53, where=None):
    """Taubin smoothing: removes scan noise and keeps the volume."""
    a = links(f, len(v)); d = np.maximum(np.asarray(a.sum(1)).ravel(), 1)[:, None]; w = 1 if where is None else where[:, None]
    for _ in range(rounds):
        for k in (lam, mu): v = v + k * w * (a @ v / d - v)
    return v


def normals(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = np.zeros_like(v)
    for k in range(3): np.add.at(o, f[:, k], n)
    return o / np.maximum(np.linalg.norm(o, axis=1), 1e-12)[:, None]


def outward(v, f):
    """Scans come with either winding: make the volume positive."""
    vol = np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum()
    return f if vol >= 0 else f[:, ::-1]


def outer(v, f, cell, deep=1, facing=False):
    """Keeps only triangles that can be seen from outside. facing also drops the inner wall of a double surface."""
    pad = 4 * cell + .02 * facing; lo = v.min(0) - pad; q = lambda p: np.floor((p - lo) / cell).astype(int)
    size = q(v.max(0) + pad) + 1; g = np.zeros(size, bool); t = v[f]
    for a in np.linspace(0, 1, 6):
        for b in np.linspace(0, 1 - a, 6): g[tuple(q(t[:, 0] * (1 - a - b) + t[:, 1] * a + t[:, 2] * b).T)] = True
    lab, _ = ndimage.label(~g); out = ndimage.binary_dilation(lab == lab[0, 0, 0], iterations=deep + 1)
    if facing:
        # small openings (mouth, nose, eyes) are closed first, so that the outside does not leak in
        lab, _ = ndimage.label(~ndimage.binary_dilation(g, iterations=4)); free = ndimage.binary_dilation(lab == lab[0, 0, 0], iterations=5, mask=~g); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
        m = t.mean(1); at = lambda d: free[tuple(np.minimum(q(m + n * d), np.array(size) - 1).T)]
        plain = (m[:, 1] > 1.38) & (m[:, 2] < .055) & (np.abs(m[:, 0]) < .062)  # scalp and throat: nothing may lie in front
        return keep(v, f, (at(.004) | at(.006) | at(.009) | at(.013)) & (~plain | at(.012) & at(.018)))
    return keep(v, f, out[tuple(q(t.mean(1)).T)])


def shade(v, n, f, cell, reach, others=()):
    """Baked soft shadow: how much matter lies in front of each vertex, plus small creases."""
    pts = np.r_[(v, *others)]; lo = pts.min(0) - 6 * cell; q = lambda p: (p - lo) / cell
    g = np.zeros(np.ceil(q(pts.max(0))).astype(int) + 7, "f4")
    np.add.at(g, tuple(np.round(q(pts)).astype(int).T), 1); g = np.minimum(g, np.percentile(g[g > 0], 70))
    g = ndimage.gaussian_filter(g, 1.1)
    s = sum(ndimage.map_coordinates(g, q(v + n * r).T, order=1) for r in reach) / len(reach)
    s = np.clip(s / np.percentile(s, 97), 0, 1)
    a = links(f, len(v)); d = np.maximum(np.asarray(a.sum(1)).ravel(), 1)[:, None]; c = np.einsum("ij,ij->i", a @ v / d - v, n)
    for _ in range(2): c = a @ c / d[:, 0]
    c = np.clip(c / (np.percentile(np.abs(c), 92) + 1e-9), -1, 1)
    return np.clip(1 - .55 * s ** 1.3 - .3 * np.maximum(c, 0) + .1 * np.maximum(-c, 0), .25, 1.1)


def noise(p, size, seed=0):
    """Soft three-dimensional value noise, 0 to 1."""
    r = np.random.default_rng(seed).random((32, 32, 32)); return ndimage.map_coordinates(r, (p / size).T % 32, order=1, mode="grid-wrap")


def way(v, f, start):
    """Distance from the start points along the surface, 0 to 1. Loose pieces continue from their nearest finished piece."""
    n = len(v); e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]
    g = sparse.coo_matrix((np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) + 1e-9, (e[:, 0], e[:, 1])), (n, n)).tocsr()
    g = g.maximum(g.T); _, lab = csgraph.connected_components(g, False)
    from scipy.spatial import cKDTree
    d = np.full(n, np.inf); left = set(range(lab.max() + 1)); src = cKDTree(start).query(v)[0]; base = 0.; first = True
    while left:
        idx = np.array([], int)
        if first: i = int(src.argmin()); first = False
        else:
            done = np.where(np.isfinite(d))[0]; todo = np.where(~np.isfinite(d))[0]
            dd, j = cKDTree(v[done]).query(v[todo]); k = int(dd.argmin()); i = int(todo[k]); base = d[done[j[k]]] + dd[k]
        idx = np.where(lab == lab[i])[0]; d[idx] = base + csgraph.dijkstra(g, False, i)[idx]; left.discard(int(lab[i]))
    return d / d.max()


def tube(points, r0, r1, sides=9, step=.006):
    """A smooth round vessel through the points."""
    p = np.asarray(points, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    from scipy.interpolate import CubicSpline, PchipInterpolator
    x = np.linspace(0, s[-1], max(3, int(s[-1] / step))); c = (CubicSpline if len(p) > 3 else PchipInterpolator)(s, p)(x)
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, [.31, .2, .93]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(t, u)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False); r = np.linspace(r0, r1, len(x))[:, None, None]
    v = (c[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])).reshape(-1, 3)
    i = np.arange((len(x) - 1) * sides).reshape(-1, sides); j = np.roll(i, -1, 1)
    return v, np.r_[np.c_[i.ravel(), j.ravel(), (i + sides).ravel()], np.c_[j.ravel(), (j + sides).ravel(), (i + sides).ravel()]]


def join(ms):
    v, f, o = [], [], 0
    for a, b in ms: v.append(a); f.append(b + o); o += len(a)
    return np.concatenate(v), np.concatenate(f)


# ------------------------------------------------------------ output
class Glb:
    def __init__(s): s.j = dict(asset=dict(version="2.0", generator="build_body_3d.py"), extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[dict()]); s.b = b""; s.n = 0

    def acc(s, a, ct, ty, target, **k):
        b = a.tobytes(); s.b += b"\0" * (-len(s.b) % 4)
        s.j["bufferViews"].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(b), target=target, **({"byteStride": a.strides[0]} if target == 34962 else {}))); s.b += b
        s.j["accessors"].append(dict(bufferView=len(s.j["bufferViews"]) - 1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=ty, **k)); return len(s.j["accessors"]) - 1

    def add(s, name, v, f, col, along=None, across=None, nrm=None):
        n = normals(v, f) if nrm is None else nrm
        # neighbours in memory = faster drawing
        order = np.argsort(v[f].mean(1) @ np.array([.02, 1, .1])); f = f[order]
        c = (v.max(0) + v.min(0)) / 2; k = np.abs(v - c).max() + 1e-9
        p = np.zeros((len(v), 4), "i2"); p[:, :3] = np.round((v - c) / k * 32767)
        q = np.zeros((len(v), 4), "i1"); q[:, :3] = np.round(n * 127)
        w = np.zeros((len(v), 4), "u1"); w[:, :3] = np.round(np.clip(col, 0, 1) * 255); w[:, 3] = np.round(np.clip(np.zeros(len(v)) if along is None else along, 0, 1) * 255)
        at = dict(POSITION=s.acc(p, 5122, "VEC3", 34962, normalized=True, min=[int(x) for x in p[:, :3].min(0)], max=[int(x) for x in p[:, :3].max(0)]),
                  NORMAL=s.acc(q, 5120, "VEC3", 34962, normalized=True), COLOR_0=s.acc(w, 5121, "VEC4", 34962, normalized=True))
        if across is not None:
            x = np.zeros((len(v), 4), "u1"); x[:, :across.shape[1]] = np.round(np.clip(across, 0, 1) * 255); at["_AUX"] = s.acc(x, 5121, "VEC4", 34962, normalized=True)
        big = len(v) > 65535
        ix = s.acc(f.astype("u4" if big else "u2").ravel(), 5125 if big else 5123, "SCALAR", 34963)
        s.j["meshes"].append(dict(name=name, primitives=[dict(attributes=at, indices=ix)]))
        s.j["nodes"].append(dict(name=name, mesh=len(s.j["meshes"]) - 1, translation=c.tolist(), scale=[float(k)] * 3)); s.j["scenes"][0]["nodes"].append(len(s.j["nodes"]) - 1); s.n += len(f)
        print(f"   {name}: {len(f)} triangles {v.min(0).round(3).tolist()} {v.max(0).round(3).tolist()}", flush=True)

    def save(s, path):
        s.b += b"\0" * (-len(s.b) % 4); s.j["buffers"][0]["byteLength"] = len(s.b)
        h = json.dumps(s.j, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4)
        open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(h) + len(s.b)) + struct.pack("<II", len(h), 0x4E4F534A) + h + struct.pack("<II", len(s.b), 0x004E4942) + s.b)
        print(f"{os.path.basename(path)}: {s.n} triangles, {os.path.getsize(path) / 1e6:.2f} MB", flush=True)


def lighter(path):
    """The same model with fewer triangles; colours and light come from the detailed one."""
    from scipy.spatial import cKDTree
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j, d = json.loads(b[20:20 + n]), b[28 + n:]; g = Glb()
    def read(i):
        a = j["accessors"][i]; w = j["bufferViews"][a["bufferView"]]; k = dict(SCALAR=1, VEC3=4, VEC4=4)[a["type"]]; t = {5122: "i2", 5120: "i1", 5121: "u1", 5123: "u2", 5125: "u4"}[a["componentType"]]
        return np.frombuffer(d, t, a["count"] * k, w["byteOffset"]).reshape(-1, k)
    for o in j["nodes"]:
        q = j["meshes"][o["mesh"]]["primitives"][0]; at = q["attributes"]; f = read(q["indices"]).reshape(-1, 3).astype("i8")
        v = read(at["POSITION"])[:, :3] / 32767. * o["scale"][0] + np.array(o["translation"]); n, c = read(at["NORMAL"])[:, :3] / 127., read(at["COLOR_0"]) / 255.; x = read(at["_AUX"]) / 255. if "_AUX" in at else None
        v2, f2 = reduce(v, f, max(60, len(f) * (1 if o["name"] in ("bones", "teeth", "kidneyopen") else LITE))); i = cKDTree(v).query(v2)[1]; own = normals(v2, f2); n2 = np.where((np.einsum("ij,ij->i", n[i], own) > .5)[:, None], n[i], own)
        g.add(o["name"], v2, f2, c[i, :3], c[i, 3], None if x is None else x[i], n2)
    g.save(os.path.join(os.path.dirname(path), "lite", os.path.basename(path)))


# ------------------------------------------------------------ sources
if len(sys.argv) == 3 and sys.argv[1] == "lite":  # python build_body_3d.py lite <file.glb>
    lighter(sys.argv[2]); sys.exit()
MESH, HRA, SEL, OUT = sys.argv[1:5]
sel = json.load(open(SEL)); names = {g: {i[0]: i[1] for i in sel[g]} for g in sel}
skin_id = sel["skin"][0][0]; _s = np.load(f"{MESH}/skin_{skin_id}.npz")["v"]
ORIGIN = np.array([(_s[:, 0].min() + _s[:, 0].max()) / 2, (_s[:, 1].min() + _s[:, 1].max()) / 2, _s[:, 2].min()])


def bp(group, rx=None, no=None):
    """BodyParts3D parts as (name, v, f): metres, y up, facing +z."""
    for i, n in names[group].items():
        p = f"{MESH}/{group}_{i}.npz"
        if not os.path.exists(p) or rx and not re.search(rx, n) or no and re.search(no, n): continue
        d = np.load(p); q = d["v"].astype("f8") - ORIGIN; v = np.c_[q[:, 0], q[:, 2], -q[:, 1]] / 1000
        v, f = clean(v, d["f"].astype("i8")); yield n, v, outward(v, f)


def hra(organ, rx=None, no=None):
    s = trimesh.load(f"{HRA}/{organ}.glb")
    for n in s.graph.nodes_geometry:
        if rx and not re.search(rx, n) or no and re.search(no, n): continue
        T, g = s.graph[n]; m = s.geometry[g]; v, f = clean(trimesh.transform_points(m.vertices, T), np.asarray(m.faces), 2e-6); yield n, v, outward(v, f)


def fit(v, a, b):
    """Moves box a onto box b."""
    a, b = np.asarray(a), np.asarray(b); return (v - a[0]) / (a[1] - a[0]) * (b[1] - b[0]) + b[0]


mirror = lambda v, f: (v * [-1, 1, 1], f[:, ::-1])


def paint(base, v, n, ao, var=.12, size=.012, seed=1):
    """Base colour with natural variation and baked shadow (shadows of living tissue are warm, not black)."""
    c = np.broadcast_to(base, v.shape) * (1 + var * (noise(v, size, seed) - .5) * 2 + var * .6 * (noise(v, size / 3, seed + 1) - .5) * 2)[:, None]
    return c * ao[:, None] ** np.array([.8, 1.15, 1.1])


# ------------------------------------------------------------ parts
def shorts(v):
    """Cloth around the hips: the smooth outer shape of every slice, one tube for the hips and one for each leg."""
    from scipy.spatial import ConvexHull
    front = (np.abs(v[:, 0]) < .065) & (v[:, 2] > .0) & (v[:, 1] < .90) & (v[:, 1] > .735); p = v[(np.abs(v[:, 0]) < .196) & ~front]
    split = .795  # height where the legs part
    ang = np.linspace(0, 2 * np.pi, 97)[:-1]; ray = np.c_[np.cos(ang), np.sin(ang)]; out = []
    for lo, hi, side in ((split - .004, .948, 0), (.70, split, 1), (.70, split, -1)):
        ys = np.arange(lo, hi, .004); R, C = [], []
        for y in ys:
            q = p[(np.abs(p[:, 1] - y) < .010) & ((p[:, 0] * side > .004) if side else True)][:, [0, 2]]; h = q[ConvexHull(q).vertices]; c = (h.min(0) + h.max(0)) / 2; e = np.roll(h, -1, 0) - h; w = h - c
            cr = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
            den = cr(ray[:, None], e[None]); t = cr(w[None], e[None]) / np.where(np.abs(den) < 1e-12, 1e-12, den); u = cr(w[None], ray[:, None]) / np.where(np.abs(den) < 1e-12, 1e-12, den)
            t[(t < 0) | (u < -1e-6) | (u > 1 + 1e-6)] = np.inf; R.append(t.min(1)); C.append(c)
        R = ndimage.gaussian_filter(np.array(R), (3, 1.6), mode=("nearest", "wrap")) + .005; C = ndimage.gaussian_filter1d(np.array(C), 3, axis=0, mode="nearest")
        if side:  # plain legs of cloth: the shape at the hem, slightly wider towards the top
            m = R[:6].mean(0); up = (ys - ys[0])[:, None]; R = m[None] * (1 + .15 * up); C = C[:6].mean(0)[None] + 0 * up
        k = len(ys); q = np.zeros((k, 96, 3)); q[..., 0] = C[:, None, 0] + R * ray[:, 0]; q[..., 1] = ys[:, None]; q[..., 2] = C[:, None, 1] + R * ray[:, 1]
        if side:
            ring = np.repeat(out[0][0][:96], 8, 0) + np.tile(np.arange(8) / 8, 96)[:, None] * np.repeat(np.roll(out[0][0][:96], -1, 0) - out[0][0][:96], 8, 0)  # lower edge of the hip cloth
            d = np.linalg.norm(q[:, :, None, ::2] - ring[None, None, :, ::2], axis=3); near = ring[d.argmin(2)][..., ::2]; w = (smooth(split - .045, split - .006, q[..., 1]) * (1 - smooth(.02, .045, d.min(2))))[..., None]
            q[..., ::2] = q[..., ::2] * (1 - w) + (near * .997 + C[-1] * .003) * w  # the legs grow out of it without a step
            q[..., 0] = side * np.maximum(q[..., 0] * side, .0015)  # they meet in one seam
        i = np.arange((k - 1) * 96).reshape(-1, 96); j = np.roll(i, -1, 1); f = np.r_[np.c_[i.ravel(), (i + 96).ravel(), j.ravel()], np.c_[j.ravel(), (i + 96).ravel(), (j + 96).ravel()]]; m = q.reshape(-1, 3)
        out.append((m, f))
    return [keep(v, f, (v[f][:, :, 1].min(1) >= split - .005) | (np.abs(v[f][:, :, 0]).max(1) > .003)) for v, f in out]  # no cloth between the legs


def skin(g):
    _, v, f = next(bp("skin")); v, f = outer(v, f, .0025, facing=True); v, f = exposed(v, f, 1.365)
    m = v[f].mean(1); d = m - [0, 1.56, -.01]; rad = np.linalg.norm(d, axis=1); head = (m[:, 1] > 1.52) & (m[:, 2] < .06)  # the scalp is scanned in several layers: keep the outermost
    a = np.round(np.c_[np.arctan2(d[:, 0], d[:, 2]) * 57.3 / 4, np.arcsin(d[:, 1] / rad) * 57.3 / 4]).astype(int) + [60, 40]; top = np.zeros((125, 80)); np.maximum.at(top, tuple(a[head].T), rad[head])
    v, f = keep(v, f, ~head | (rad > top[tuple(np.clip(a, 0, [124, 79]).T)] - .0024 - .02 * (np.abs(m[:, 0]) > .066))); v, f = biggest(v, f); print("   visible skin:", len(f))
    cloth = shorts(v); c = v[f].mean(1)
    v, f = keep(v, f, ~((c[:, 1] > .714) & (c[:, 1] < .930) & (np.abs(c[:, 0]) < .19))); v, f = biggest(v, f)  # nothing is modelled under the cloth
    v, f = reduce(v, f, 62000); x, y, z = v.T; v = relax(v, f, 40, .6, 0, smooth(1.375, 1.395, y) * (1 - smooth(1.435, 1.45, y)) * (1 - smooth(.03, .05, np.abs(x))) * smooth(.0, .02, z)); v = relax(v, f, 2); n = normals(v, f); x, y, z = v.T
    ao = shade(v, n, f, .006, (.008, .016, .028))
    c = paint(rgb("#d9a27f"), v, n, ao, .05, .03)
    cheek = np.exp(-(((np.abs(x) - .035) / .018) ** 2 + ((y - 1.505) / .016) ** 2)) * (z > .03); lips = np.exp(-((x / .019) ** 4 + ((y - 1.4735) / .0062) ** 4)) * (z > .06)
    c = mix(c, c * [1.04, .84, .82], .6 * cheek); c = mix(c, c * [.95, .68, .68], .75 * lips); c = mix(c, c * [1.02, .87, .84], .5 * (np.abs(x) > .2) * (y < .8))
    g.add("skin", v, f, c, y / 1.655, nrm=n)
    v, f = join(cloth); n = normals(v, f); ao = .93 + .07 * n[:, 1]; y = v[:, 1]; seam = (y > .932) | (y < .708)
    g.add("shorts", v, f, paint(rgb("#245c6d"), v, n, ao, .05, .02) * np.where(seam, 1.25, 1)[:, None], y / 1.655, nrm=n)


MISNAMED = r"subscapularis|fibularis|levator scapulae"  # muscles that BodyParts3D lists among the bones


def bones(g):
    out, teeth = [], []
    for n, v, f in bp("bones", no=MISNAMED):
        k = "tooth" if "tooth" in n else "soft" if re.search("cartilage|disk", n) else "bone"
        m = reduce(v, f, len(f) * (.6 if k == "tooth" else .5)); (teeth if k == "tooth" else out).append((k, *m))
    v, f = join([m[1:] for m in out]); kind = np.concatenate([np.full(len(m[1]), m[0] == "soft") for m in out])
    n = normals(v, f); ao = shade(v, n, f, .005, (.004, .009, .018)); y = v[:, 1]
    c = paint(rgb("#ead9b8"), v, n, ao, .08, .02); c = mix(c, c * [.93, .84, .7], .5 * smooth(.55, .8, noise(v, .009, 8)))
    c = np.where(kind[:, None], paint(rgb("#b9cdd2"), v, n, ao, .05), c)
    g.add("bones", v, f, c, y / 1.655, nrm=n)
    v, f = join([m[1:] for m in teeth]); n = normals(v, f); ao = shade(v, n, f, .0015, (.001, .003))
    g.add("teeth", v, f, paint(rgb("#fbf6ea"), v, n, ao, .03), (v[:, 0] - v[:, 0].min()) / np.ptp(v[:, 0]), nrm=n)


TENDON = r"tendon|tract|aponeurosis|ligament|linea|tendinous"
NOT_MUSCLE = r"white matter|urethra|tuber|spleen|aponeurosis|ligament|linea|tendinous"


def muscles(g):
    have = {}
    for n, v, f in [*bp("muscles", no=NOT_MUSCLE), *bp("bones", MISNAMED)]: have[n] = (v, f)
    for n in list(have):
        for a, b in (("right", "left"), ("left", "right")):
            m = re.sub(rf"\b{a}\b", b, n)
            if m != n and m not in have and m in names["muscles"].values(): have[m] = mirror(*have[n])
    parts = list(have.items()); total = sum(len(f) for _, (v, f) in parts); print(len(parts), "muscles", total)
    V, F, A, X, C, o = [], [], [], [], [], 0
    for i, (n, (v, f)) in enumerate(parts):
        v, f = reduce(v, f, max(50, len(f) * min(1, 125000 / total))); v = relax(v, f, 2)
        d = v - v.mean(0); w, e = np.linalg.eigh(d.T @ d); ax = e[:, 2] * np.sign(e[1, 2] or 1); t = d @ ax; t = (t - t.min()) / max(np.ptp(t), 1e-6)
        long = np.sqrt(w[2] / max(w[1], 1e-12)); s1, s2 = d @ e[:, 1], d @ e[:, 0]
        r = np.random.default_rng(sum(map(ord, n.replace("left", "right")))); base = rgb("#a8322c") * (1 + .16 * (r.random() - .5)) * [1, 1 + .3 * (r.random() - .5), 1 + .2 * (r.random() - .5)]
        c = np.broadcast_to(base, v.shape) * (1 + .22 * (noise(np.c_[s1 * 6, s2 * 6, t * .02], .008, i % 7) - .5))[:, None]
        ends = np.clip((1 - smooth(.02, .16, t)) + smooth(.84, .98, t), 0, 1) * (.75 if long > 2.2 else .25)
        c = mix(c, np.broadcast_to(rgb("#e6d3bd"), v.shape), 1. * np.ones(len(v)) if re.search(TENDON, n) else ends)
        V.append(v); F.append(f + o); o += len(v); A.append(t); C.append(c); X.append(np.c_[(s1 - s1.min()) / .12 % 1, np.full(len(v), r.random()), np.zeros(len(v)) if re.search(TENDON, n) else np.sin(np.pi * t)])
    v, f, c = np.concatenate(V), np.concatenate(F), np.concatenate(C); v0 = len(f)
    n = normals(v, f); ao = shade(v, n, f, .005, (.003, .008, .016)); a, x = np.concatenate(A), np.concatenate(X)
    c = c * ao[:, None] ** np.array([.8, 1.2, 1.15])
    for name, side in (("muscles", v[f].mean(1)[:, 0] < 0), ("musclesleft", v[f].mean(1)[:, 0] >= 0)):
        i, k = np.unique(f[side], return_inverse=True); g.add(name, v[i], k.reshape(-1, 3), c[i], a[i], x[i], nrm=n[i])


def vessel_paths():
    """BodyParts3D has the vessels of the trunk only. The main vessels of the arms, legs and head follow the bones."""
    b = {n: v for n, v, _ in bp("bones", "humerus|radius|ulna|femur|tibia|(first|fifth|third) metacarpal|first metatarsal|fifth metatarsal|frontal|mandible|temporal bone")}
    top = lambda v, k=.03: v[v[:, 1] > v[:, 1].max() - k].mean(0); low = lambda v, k=.03: v[v[:, 1] < v[:, 1].min() + k].mean(0)
    at = lambda v, t: v[np.abs(v[:, 1] - (v[:, 1].min() + t * np.ptp(v[:, 1]))) < .012].mean(0)
    art, vein = [], []
    for side, s in (("right", -1), ("left", 1)):
        H, R, U, F_, T = (b[f"{side} {k}"] for k in ("humerus", "radius", "ulna", "femur", "tibia")); M3, MT = b[f"{side} third metacarpal bone"], b[f"{side} first metatarsal bone"]; M1 = b[f"{side} first metacarpal bone"]; M5 = b[f"{side} fifth metacarpal bone"]
        inn = np.array([-s, 0, 0]); fr = np.array([0, 0, 1.])
        elbow = low(H) + fr * .016
        arm = [[s * .083, 1.368, .003], [s * .118, 1.352, .004], at(H, .84) + inn * .02 + fr * .004, at(H, .5) + inn * .018 + fr * .006, at(H, .2) + inn * .012 + fr * .014, elbow]
        art += [(arm, .0042, .0029), ([elbow, at(R, .7) + fr * .014, at(R, .3) + fr * .012, low(R) + fr * .011, M1.mean(0) + fr * .008], .0024, .0013), ([elbow, at(U, .7) + fr * .013, at(U, .3) + fr * .012, low(U) + fr * .011, M5.mean(0) + fr * .01], .0024, .0013),
                ([M1.mean(0) + fr * .008, M3.mean(0) + fr * .013, M5.mean(0) + fr * .01], .0013, .0012)]
        vein += [([M1.mean(0) - fr * .008, low(R) + s * np.array([.012, 0, 0]), at(R, .5) + s * np.array([.018, 0, .0]) + fr * .012, elbow + s * np.array([.018, 0, 0]) + fr * .006, at(H, .5) + s * np.array([.014, 0, 0]) + fr * .024, at(H, .9) + fr * .03 + inn * .01, [s * .09, 1.366, .02]], .0016, .0036)]
        groin = np.array([s * .054, .842, .06]); knee = low(F_, .02) - fr * .026
        leg = [groin, at(F_, .8) + inn * .03 + fr * .026, at(F_, .55) + inn * .026 + fr * .01, at(F_, .3) + inn * .02 - fr * .012, knee, at(T, .86) - fr * .024]
        art += [(leg, .0050, .0036), ([leg[-1], at(T, .7) - fr * .016 + inn * .004, at(T, .35) - fr * .013 + inn * .004, low(T) + inn * .012 - fr * .012, MT.mean(0) - np.array([0, .012, 0])], .0029, .0015),
                ([leg[-1], at(T, .74) + s * np.array([.02, 0, 0]) + fr * .004, at(T, .4) + s * np.array([.014, 0, 0]) + fr * .008, low(T) + fr * .02, MT.mean(0) + np.array([s * .01, .014, 0])], .0026, .0014), ([groin, at(F_, .74) + fr * .012 + inn * .012, at(F_, .5) - fr * .02, at(F_, .34) - fr * .024], .0032, .0016)]
        vein += [([MT.mean(0) + np.array([0, .012, 0]), low(T) + inn * .024 + fr * .006, at(T, .5) + inn * .03, at(T, .92) + inn * .042 - fr * .01, at(F_, .3) + inn * .046, at(F_, .7) + inn * .044 + fr * .03, [s * .043, .842, .054]], .0017, .0042),
                 ([at(T, .86) - fr * .028 + inn * .006, knee + inn * .007 - fr * .002, at(F_, .3) + inn * .027 - fr * .014, at(F_, .55) + inn * .034 + fr * .006, at(F_, .8) + inn * .038 + fr * .022, [s * .04, .842, .05]], .0036, .0052)]
        # neck and head
        jaw = np.array([s * .036, 1.452, .008]); art += [([[s * .014 if s < 0 else .017, 1.396, .015], [s * .024, 1.42, .014], jaw], .0036, .0034), ([jaw, [s * .05, 1.475, .004], [s * .067, 1.51, .004], [s * .066, 1.56, .012], [s * .05, 1.60, .03]], .0021, .0009), ([jaw, [s * .046, 1.468, .03], [s * .036, 1.49, .062], [s * .022, 1.515, .075], [s * .014, 1.54, .07]], .0017, .0008),
                ([jaw, [s * .030, 1.48, -.002], [s * .022, 1.508, .008], [s * .016, 1.525, .014]], .0028, .0022), ([[s * .067, 1.51, .004], [s * .072, 1.545, -.02], [s * .056, 1.59, -.05]], .0014, .0008)]
        vein += [([[s * .04, 1.50, -.012], [s * .042, 1.455, -.002], [s * .034, 1.42, .018], [s * .027, 1.40, .021]], .0036, .0046), ([[s * .058, 1.56, .03], [s * .07, 1.51, .012], [s * .054, 1.46, .008], [s * .048, 1.41, .014], [s * .045, 1.372, .022]], .0013, .0022)]
    return art, vein


def blood(g):
    heart = np.array([[.012, 1.262, .02]]); red, blue = [], []
    for n, v, f in bp("blood", no="pulmonary"):
        m = relax(*reduce(v, f, len(f) * .7), 3) if False else reduce(v, f, len(f) * .7); (blue if re.search("vein|cava", n) else red).append((relax(m[0], m[1], 3), m[1]))
    art, vein = vessel_paths()
    red += [tube(*t) for t in art]; blue += [tube(*t) for t in vein]
    for name, ms, col in (("arteries", red, "#c4161c"), ("veins", blue, "#3a4f9e")):
        v, f = join(ms); n = normals(v, f); ao = shade(v, n, f, .004, (.004, .009))
        a = way(v, f, heart); g.add(name, v, f, paint(rgb(col), v, n, ao, .08), a, nrm=n)


def brain(g):
    a = [[-.0683, .7565, -.0847], [.0681, .9026, .0824]]; b = [[-.067, 1.493, -.092], [.067, 1.645, .076]]
    col, ms = [], []
    for n, v, f in hra("brain", no="white_matter|ventricle|nucle|thalam|callos|pallid|putamen|caudate|fornix|commiss|amygd|hippoc"):
        ms.append((v, f)); r = np.random.default_rng(sum(map(ord, n[:-2]))).random(3)
        base = rgb("#d9a08f") if re.search("cerebell", n) else rgb("#e6cdb8") if re.search("pons|medulla|midbrain|pedunc|tectum|tegment", n) else rgb("#e2aca4")
        col.append(np.broadcast_to(base * (1 + .07 * (r - .5)), v.shape))
    for n, v, f in hra("brain", "white_matter_of_hindbrain"): ms.append((v, f)); col.append(np.broadcast_to(rgb("#e6cdb8"), v.shape))
    v, f = join(ms); c0 = np.concatenate(col); v1, f1 = outer(v, f, .0016, 1)
    v2, f2 = reduce(v1, f1, 62000); v2 = relax(v2, f2, 2)
    from scipy.spatial import cKDTree
    c = c0[cKDTree(v).query(v2)[1]]; v = fit(v2, a, b); n = normals(v, f2); ao = shade(v, n, f2, .0022, (.002, .0045))
    c = c * (1 + .1 * (noise(v, .006, 3) - .5))[:, None] * ao[:, None] ** np.array([1., 1.5, 1.4])
    g.add("brain", v, f2, c, noise(v, .02, 9), nrm=n)


def eyes(g):
    at = np.array([.0315, 1.5452, .0585])  # replaced by the scan's own eyeball when it is there
    ball = [v for n, v, f in bp("eyes", "eyeball")]
    if ball:
        q = ball[0][ball[0][:, 0] > 0]; at = (q.min(0) + q.max(0)) / 2; print("   eyeball", q.min(0).round(4), q.max(0).round(4))
    src = np.array([.0365, .8103, .0835]); k = 1.0
    if ball: k = np.ptp(q[:, 1]) / .0244
    pick = (("sclera", "sclera", 5000), ("retina", "VH_M_retina", 4000), ("macula", "macula", 900), ("disc", "optic_disc", 900), ("iris", "iris", 5000), ("lens", "VH_M_lens", 1400), ("cornea", "cornea_L", 2600))
    for name, rx, k_ in pick:
        _, v, f = next(hra("eye", rx)); v, f = reduce(v, f, k_); v = (v - src) * k + at
        n = normals(v, f); d = v - at; r = np.hypot(d[:, 0], d[:, 1]) / k; back = -d[:, 2] / (.012 * k); ang = np.arctan2(d[:, 1], d[:, 0])
        if name == "sclera": c = mix(np.broadcast_to(rgb("#f7f4ef"), v.shape), np.broadcast_to(rgb("#d98a7d"), v.shape), .5 * smooth(.0, .9, back) + .35 * smooth(.62, .8, noise(d * [1, 1, .4], .0016, 2)) * smooth(.0055, .009, r))
        elif name == "iris": c = mix(np.broadcast_to(rgb("#7a4a22"), v.shape), np.broadcast_to(rgb("#c08a4a"), v.shape), .5 + .5 * np.sin(ang * 46 + 3 * np.sin(ang * 9))) * (1 - .7 * smooth(.0046, .0058, r) - .55 * (1 - smooth(.0018, .0026, r)))[:, None]
        elif name == "retina": c = mix(np.broadcast_to(rgb("#d9582e"), v.shape), np.broadcast_to(rgb("#8f1d16"), v.shape), smooth(.55, .75, noise(d, .0022, 5)))
        else: c = np.broadcast_to(rgb(dict(macula="#f2b63a", disc="#ffe2a8", lens="#dfeefa", cornea="#eaf6ff")[name]), v.shape)
        m = mirror(v, f); g.add(name, *join([(v, f), m]), np.r_[c, c], np.r_[r, r] / .0125)
    v, f = tube(np.c_[np.zeros(12), np.zeros(12), np.linspace(0, .0005, 12)] + at, .0021, .0021) if False else (None, None)
    pupil = np.linspace(0, 2 * np.pi, 33)[:-1]; pv = np.r_[[[0, 0, 0]], np.c_[np.cos(pupil), np.sin(pupil), pupil * 0] * .0021] * k + at + [0, 0, .0093 * k]; pf = np.array([[0, i + 1, (i + 1) % 32 + 1] for i in range(32)])
    g.add("pupil", *join([(pv, pf), mirror(pv, pf)]), np.zeros((66, 3)) + .01)
    s = at + [-.0025, 0, -.0115 * k]; ner = [tube([s * [i, 1, 1], (s + [-.006, .001, -.014]) * [i, 1, 1], (s + [-.018, .003, -.032]) * [i, 1, 1], [0, at[1] + .004, at[2] - .056]], .0022, .0024, 10, .002) for i in (1, -1)]
    ner += [tube([[0, at[1] + .004, at[2] - .056], [i * .014, at[1] + .006, at[2] - .072], [i * .022, at[1] + .01, at[2] - .092], [i * .02, at[1] + .012, at[2] - .13]], .0024, .0016, 10, .003) for i in (1, -1)]
    v, f = join(ner); n = normals(v, f); g.add("nerve", v, f, paint(rgb("#f0d9a0"), v, n, np.ones(len(v)), .08), np.clip((s[2] - v[:, 2]) / .12, 0, 1), nrm=n)


def heart(g):
    wall, art, vein = [], [], []
    for n, v, f in bp("heart", no="valve|septal"):
        (wall if "wall" in n else vein if re.search("vein|sinus", n) else art).append((v, f))
    v, f = join(wall); v, f = outer(v, f, .002, 2); v, f = reduce(v, f, 26000); v = relax(v, f, 5); n = normals(v, f); ao = shade(v, n, f, .003, (.003, .007))
    y = v[:, 1]; c = paint(rgb("#a5302b"), v, n, ao, .16, .008)
    fat = smooth(.52, .75, noise(v, .011, 6)) * smooth(1.235, 1.262, y); c = mix(c, np.broadcast_to(rgb("#e3b46c"), v.shape) * ao[:, None], .65 * fat)
    g.add("heart", v, f, c, np.clip((y - y.min()) / np.ptp(y), 0, 1), nrm=n)
    for name, ms, col in (("coronary", art, "#d8131b"), ("cardiacveins", vein, "#3d4f9a")):
        if ms: v, f = join(ms); n = normals(v, f); v = v + n * .0004; g.add(name, v, f, paint(rgb(col), v, n, np.ones(len(v)), .06), way(v, f, v[v[:, 1].argmax()][None]), nrm=n)
    ms = [reduce(v, f, len(f) * .8) for n, v, f in bp("blood", "ascending aorta|arch of aorta|superior vena cava|brachiocephalic a|pulmonary artery")]
    big = []; cut = []
    for (nme, v, f) in bp("blood", "ascending aorta|arch of aorta|superior vena cava|pulmonary (artery|vein)"):
        near = np.abs(v[f].mean(1)[:, 0] - .008) < .045
        if "pulmonary" in nme: near &= v[f].mean(1)[:, 1] > 1.268
        v, f = keep(v, f, near); v = relax(v, f, 4); big.append((v, f)); cut.append(np.broadcast_to(rgb("#4a5cae" if re.search("cava|pulmonary artery", nme) else "#cf3b36"), v.shape))
    v, f = join(big); n = normals(v, f); g.add("greatvessels", v, f, np.concatenate(cut) * shade(v, n, f, .004, (.004, .009))[:, None], np.clip((v[:, 1] - 1.25) / .12, 0, 1), nrm=n)


def lungs(g):
    ms, cs = [], []
    for n, v, f in bp("lungs", "lobe"):
        v, f = reduce(v, f, 11000); ms.append((relax(v, f, 6), f)); cs.append(np.broadcast_to(rgb("#dd9d93") * (1 + .05 * (rng.random() - .5)), v.shape))
    v, f = join(ms); n = normals(v, f); ao = shade(v, n, f, .005, (.003, .008)); base = np.concatenate(cs)
    c = base * (1 + .12 * (noise(v, .018, 2) - .5))[:, None] * ao[:, None] ** np.array([.8, 1.2, 1.1]); cell = smooth(.6, .8, noise(v, .006, 3)); c = mix(c, c * [.8, .66, .7], .55 * cell)
    g.add("lungs", v, f, c, (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1]), nrm=n)
    ms = [(v, f) for n, v, f in bp("lungs", "trachea|bronchus")]; ms = [reduce(v, f, 12000) for v, f in ms]
    v, f = join(ms); n = normals(v, f); ring = .5 + .5 * np.sin(v[:, 1] * 2 * np.pi / .0062); c = mix(paint(rgb("#e7b9ab"), v, n, np.ones(len(v)), .05), np.broadcast_to(rgb("#f3e6d8"), v.shape), ring * smooth(1.26, 1.28, v[:, 1])); g.add("airways", v, f, c * shade(v, n, f, .003, (.003, .006))[:, None], 1 - (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1]), nrm=n)


def liver(g):
    for name, rx, col in (("liver", "^liver", "#7e2f22"), ("gallbladder", "gall", "#5d7a35")):
        v, f = join([(v, f) for n, v, f in bp("liver", rx)]); v, f = outer(v, f, .003, 2); v, f = reduce(v, f, 20000 if name == "liver" else 4000); v = relax(v, f, 8); n = normals(v, f)
        g.add(name, v, f, paint(rgb(col), v, n, shade(v, n, f, .005, (.004, .01)), .1, .009), (v[:, 0].max() - v[:, 0]) / np.ptp(v[:, 0]), nrm=n)


def stomach(g):
    for name, rx, col in (("stomach", "^stomach", "#d98f7a"), ("esophagus", "esoph", "#cf8a78"), ("pancreas", "pancreas", "#e0b27a")):
        v, f = join([(v, f) for n, v, f in bp("stomach", rx)]); v = relax(v, f, 6 if name != "pancreas" else 2); n = normals(v, f); ao = shade(v, n, f, .004, (.003, .008))
        a = 1 - (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1]) if name != "pancreas" else (v[:, 0].max() - v[:, 0]) / np.ptp(v[:, 0])
        c = paint(rgb(col), v, n, ao, .14 if name == "pancreas" else .07, .005 if name == "pancreas" else .012)
        if name == "stomach": c = mix(c, c * [.95, .62, .6], .6 * smooth(.62, .74, noise(v * [1, .5, 1], .007, 12)))
        g.add(name, v, f, c, a, nrm=n)


def gut(g):
    duo = next(bp("stomach", "duodenum")); box = [[-.116, .043, -.019], [.143, .411, .139]]; to = [[-.112, .86, -.008], [.114, 1.108, .094]]
    v, f = duo[1], duo[2]; v, f = reduce(v, f, 5000); small = [(relax(v, f, 4), f)]
    for n, v, f in hra("smallint", "jejunum|ileum"): small.append((fit(v, box, to), f))
    v, f = join(small); n = normals(v, f); ao = shade(v, n, f, .004, (.004, .009)); a = way(v, f, np.array([[.0, 1.1, .05]]))
    c = paint(rgb("#dfa08c"), v, n, ao, .07); c = mix(c, c * [.92, .66, .64], .5 * smooth(.62, .76, noise(v, .006, 12))); g.add("smallgut", v, f, c, a, nrm=n)
    large = [(fit(v, box, to), f) for n, v, f in hra("colon", "caecum|colon|flexure|appendix|rectum", "valve")]
    v, f = join(large); v = np.where((v[:, 1] < .86)[:, None], np.c_[v[:, 0], .86 - (.86 - v[:, 1]) * .9, v[:, 2]], v); n = normals(v, f); ao = shade(v, n, f, .004, (.004, .01)); a = way(v, f, np.array([[-.08, .9, .05]]))
    g.add("colon", v, f, paint(rgb("#c97f6c"), v, n, ao, .1), a, nrm=n)


def kidneys(g):
    box = [[.0337, .2498, -.0687], [.1094, .3564, .0138]]; to = [[.034, 1.012, -.062], [.098, 1.122, .008]]
    def side(ms, m): return [mirror(*x) if m else x for x in ms]
    cap = [(fit(v, box, to), f) for n, v, f in hra("kidney", "capsule")]; cap = [reduce(*biggest(*outer(*x, .001, facing=True)), 9000) for x in cap]
    v, f = cap[0]; v = relax(v, f, 4)
    v2, f2 = mirror(v, f); v2 = v2 - [0, .012, 0]; v, f = v2, f2; n = normals(v, f)
    # the right kidney is whole; the left one is opened at the front to show the filter units
    g.add("kidney", v, f, paint(rgb("#8e3128"), v, n, shade(v, n, f, .004, (.004, .009)), .1, .008), (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1]), nrm=n)
    v, f = cap[0]; v = relax(v, f, 4); mid = v.mean(0); face = np.array([.45, 0, .89]); d = (v[f].mean(1) - mid) @ face; v, f = keep(v, f, d < .0); n = normals(v, f)
    ms = [(v, f)]; cs = [paint(rgb("#8e3128"), v, n, np.ones(len(v)), .1, .008)]
    for rx, col, k in (("outer_cortex", "#b5574a", 9000), ("renal_column", "#c9776a", 12000), ("pyramid", "#93271f", 14000), ("papilla", "#f0c9a0", 900), ("hilum", "#ecc58c", 3000)):
        p = [(fit(v, box, to), f) for n, v, f in hra("kidney", rx)]; tot = sum(len(x[1]) for x in p)
        for v, f in p:
            v, f = reduce(v, f, len(f) * min(1, k / tot))
            d = (v - mid) @ face; v = v - face * np.maximum(d - dict(outer_cortex=0, renal_column=.0003, pyramid=.0008, papilla=.0012, hilum=.0005)[rx], 0)[:, None]  # flat cut
            ms.append((v, f)); n = normals(v, f); cs.append(paint(rgb(col), v, n, np.ones(len(v)), .1, .004))
    v, f = join(ms); n = normals(v, f); g.add("kidneyopen", v, f, np.concatenate(cs) * shade(v, n, f, .003, (.003, .006))[:, None], (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1]), nrm=n)
    tub = [tube([[s * .045, 1.06 - (.012 if s < 0 else 0), -.018], [s * .036, 1.03, .0], [s * .034, .97, .012], [s * .036, .91, -.01], [s * .03, .87, -.025], [s * .012, .845, .0]], .0032, .0026, 10) for s in (1, -1)]
    v, f = join(tub); n = normals(v, f); g.add("ureters", v, f, paint(rgb("#e6bd7a"), v, n, np.ones(len(v)), .06), 1 - (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1]), nrm=n)
    for nme, v, f in bp("kidneys", "bladder"): v, f = reduce(v, f, 4000); v = relax(v, f, 5); n = normals(v, f); g.add("bladder", v, f, paint(rgb("#dba27c"), v, n, np.ones(len(v)), .07), v[:, 1] * 0 + 1, nrm=n)


if __name__ == "__main__":
    os.makedirs(OUT + "/lite", exist_ok=True)
    for p in sys.argv[5:]:
        g = Glb(); globals()[p](g); g.save(f"{OUT}/{p}.glb"); lighter(f"{OUT}/{p}.glb")
