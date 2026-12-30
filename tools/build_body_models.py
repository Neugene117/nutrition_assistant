"""Builds the lightweight anatomical GLB files used by the 3D Human Body page.

Source : BodyParts3D 3.0, (c) The Database Center for Life Science, CC BY-SA 2.1 Japan
         https://github.com/Kevin-Mattheus-Moerman/BodyParts3D (STL conversion)
Usage  : python build_body_models.py <BodyParts3D_data folder> <output folder>
Needs  : pip install trimesh fast-simplification networkx scipy
"""
import glob, os, re, sys
import numpy as np, trimesh, fast_simplification

SRC, OUT = sys.argv[1], sys.argv[2]
names = {}
for fn in ("composite_parts.txt", "conventional_part_of.txt", "parts_list_e.txt"):
    for line in open(os.path.join(SRC, fn), errors="ignore"):
        p = line.rstrip("\n").split("\t")
        for i in range(0, len(p) - 1, 2):
            names.setdefault(p[i].strip('"'), p[i + 1])
stl = {os.path.basename(f)[:-4]: f for f in glob.glob(SRC + "/stl/*.stl")}
SKIP = re.compile(r"penis|prostate|testis|epididymis|deferent|seminal|sphincter", re.I)

BONE = r"bone|vertebra\b|atlas|^axis$|rib$|scapula|clavicle|humerus|radius$|ulna$|femur|tibia$|fibula|patella|phalanx|sacrum|coccyx|sternum|manubrium|xiphoid|mandible|maxilla|vomer|ethmoid|sphenoid|concha|calcaneus|talus|capitate|hamate|lunate|scaphoid|trapezium|trapezoid|triquetral|pisiform|tooth|costal cartilage|intervertebral disk"
BRAIN = r"gyrus|lobe$|parietal lobule|cerebellum|pons$|medulla oblongata|midbrain|corpus callosum|thalamus|insula|occipital lobe|temporal pole|orbital gyr|cuneus|pole"
VESSEL = r"aorta|artery|vein|vena cava|arteries"
GROUPS = {  # name: (regex, max triangles, colour, exclude regex)
    "skin": (r"^skin$", 26000, "#e8b79a", None),
    "bones": (BONE, 60000, "#efe6d2", r"muscle|disk of$"),
    "muscles": (None, 70000, "#b8433f", None),
    "brain": (BRAIN, 26000, "#e59aa5", r"lung|thymus|vein|artery"),
    "eyes": (r"^eyeball|optic nerve|optic chiasm", 5000, "#f4f7fb", None),
    "heart": (r"ventricle$|atrium$|^heart|auricle|wall of|interventricular septum|interatrial|coronary|cardiac vein|mitral|tricuspid valve|pulmonary valve|aortic valve", 12000, "#c9302c", r"lateral ventricle|third|fourth|papillary"),
    "blood": (VESSEL, 26000, "#d8232a", r"coronary|cardiac"),
    "lungs": (r"lobe of (left |right )?lung|bronchus|trachea", 14000, "#e79a94", None),
    "liver": (r"^liver|gallbladder", 7000, "#8a3b2a", None),
    "stomach": (r"^stomach|esophagus|duodenum|pancreas", 8000, "#e0946a", None),
    "gut": (r"colon|jejunum|ileum|appendix|rectum|cecum", 18000, "#d98b7c", r"longus|vertebra"),
    "kidneys": (r"kidney|ureter|urinary bladder|adrenal", 7000, "#9c3f35", None),
}
used, center = set(), None
def pick(rx, ex):
    r = []
    for k in stl:
        n = names.get(k, "").replace(", nsn", "")
        if not n or SKIP.search(n) or k in used: continue
        if re.search(rx, n, re.I) and not (ex and re.search(ex, n, re.I)): r.append(k)
    return r

def simplify(m, target):
    m.merge_vertices()
    if len(m.faces) > target:
        v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=int(target), agg=5)
        m = trimesh.Trimesh(v, f, process=True)
    # Some scans are non-manifold and resist edge collapse: snap vertices to a growing grid instead.
    cell = 1.0
    while len(m.faces) > target * 1.4 and cell < 12:
        q = np.round(m.vertices / cell).astype(int)
        _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
        f = inv.reshape(-1)[m.faces]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        f = f[np.unique(np.sort(f, axis=1), axis=0, return_index=True)[1]]
        m = trimesh.Trimesh(m.vertices[first], f, process=True); cell *= 1.35
    return m

order = [g for g in GROUPS if g != "muscles"]
chosen = {}
for g in order:
    chosen[g] = pick(GROUPS[g][0], GROUPS[g][3]); used |= set(chosen[g])
OTHER = re.compile(r"ventricle|commissure|canal|colliculus|fornix|plexus|taenia|nucleus|pallidus|putamen|amygdala|hippocampus|optic|geniculate|stria|gland|thymus|valve|membrane|pineal|habenula|fossa|foramen|septum|lamina|body$|gingiva|ear$|capsule|peduncle|aqueduct|hypothal|duct|lobe|mouth|tongue|larynx|epiglottis|spinal cord|retinaculum|papillary|cartilage|chiasm|pharynx|tonsil|nerve", re.I)
chosen["muscles"] = [k for k in stl if k not in used and names.get(k) and not SKIP.search(names[k]) and not OTHER.search(names[k]) and not re.search("hair|intercostal|levatores|brow|lash", names[k])]

skin = trimesh.load(stl["FMA7163"]); lo, hi = skin.bounds
print("skin bounds mm", lo, hi)
cx, cy, z0 = (lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]
for g, keys in chosen.items():
    _, target, colour, _ = GROUPS[g]
    sizes = {k: os.path.getsize(stl[k]) for k in keys}; tot = sum(sizes.values()) or 1
    parts = []
    for k in keys:
        m = trimesh.load(stl[k])
        share = max(24, target * (sizes[k]/tot) ** 0.8 / sum((s/tot) ** 0.8 for s in sizes.values()))
        m = simplify(m, share)
        if g == "skin":
            c = m.triangles_center; h = hi[2]-lo[2]
            zf = (c[:, 2]-z0)/h
            pelvis = (zf > .40) & (zf < .53) & (abs(c[:, 0]-cx) < 75)
            m.update_faces(~pelvis); m.remove_unreferenced_vertices()
        parts.append(m)
    if not parts: print("EMPTY", g); continue
    m = trimesh.util.concatenate(parts)
    v = m.vertices - [cx, cy, z0]
    m.vertices = np.c_[v[:, 0], v[:, 2], -v[:, 1]] / 1000.0   # mm z-up -> metres y-up
    m = trimesh.Trimesh(m.vertices, m.faces, process=False); _ = m.vertex_normals
    rgb = [int(colour[i:i+2], 16) for i in (1, 3, 5)] + [255]
    m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=rgb, roughnessFactor=.6, metallicFactor=0.0))
    trimesh.Scene({g: m}).export(os.path.join(OUT, g + ".glb"), include_normals=True)
    print(f"{g:8s} parts={len(keys):3d} tris={len(m.faces):6d} kb={os.path.getsize(os.path.join(OUT,g+'.glb'))//1024} y={m.bounds[0][1]:.2f}-{m.bounds[1][1]:.2f}", [names[k] for k in keys][:9])
print("unassigned:", [names.get(k) for k in stl if k not in used and k not in chosen["muscles"]][:200])
