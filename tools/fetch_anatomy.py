"""Step 1 of the 3D body: streams the full-resolution BodyParts3D scans, simplifies each one and keeps only the small result.

Source : BodyParts3D, (c) The Database Center for Life Science, CC BY-SA 2.1 Japan
Usage  : python fetch_anatomy.py <selection.json> <output folder> group [group ...]
         selection.json = {group: [[id, name, path in the GitHub repository, bytes], ...]}
Needs  : pip install trimesh fast-simplification numpy
"""
import gzip, io, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, fast_simplification

RAW = "https://raw.githubusercontent.com/Kevin-Mattheus-Moerman/BodyParts3D/HEAD/"
BUDGET = dict(skin=5000000, bones=170000, muscles=230000, blood=60000, stomach=30000, heart=60000, eyes=10000, lungs=60000, liver=26000, kidneys=26000)  # triangles for each group; the skin keeps all, its hidden inner wall is removed in step 2
STL = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])


def get(path):
    for t in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(RAW + urllib.parse.quote(path), headers={"Accept-Encoding": "gzip"}), timeout=60)
            b = r.read()
            return gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b
        except Exception as e:
            err = e; time.sleep(1 + t)
    raise err


def mesh(b, target):
    n = int(np.frombuffer(b, "<u4", 1, 80)[0])
    if len(b) == 84 + 50 * n:
        tri = np.frombuffer(b, STL, n, 84)["v"].reshape(-1, 3)
    else:  # text STL
        tri = np.array([l.split()[1:] for l in io.StringIO(b.decode("ascii", "ignore")) if l.lstrip().startswith("vertex")], "f4")
    v, inv = np.unique(np.round(tri, 3), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3).astype("i4")
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    if len(f) > target:
        v, f = fast_simplification.simplify(v.astype("f4"), f, target_count=int(target), agg=5)
    return v.astype("f4"), f.astype("i4")


if __name__ == "__main__":
    sel, out = json.load(open(sys.argv[1])), sys.argv[2]
    for g in sys.argv[3:]:
        items, w = sel[g], None
        w = {i[0]: i[3] ** .6 for i in items}; tot = sum(w.values()); t0 = time.time(); done = 0
        todo = [i for i in items if not os.path.exists(f"{out}/{g}_{i[0]}.npz")]
        def one(i):
            v, f = mesh(get(i[2]), max(60, BUDGET[g] * w[i[0]] / tot))
            np.savez_compressed(f"{out}/{g}_{i[0]}.npz", v=v, f=f); return len(f), i[3]
        with ThreadPoolExecutor(6) as ex:
            for k, (n, size) in enumerate(ex.map(one, todo)):
                done += size
                if k % 40 == 0 or k == len(todo) - 1: print(f"{g} {k + 1}/{len(todo)} {done / 1e6:.0f} MB {time.time() - t0:.0f}s", flush=True)
