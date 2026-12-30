"""Step 0 of the 3D body: decides which BodyParts3D scans belong to which part of the body and writes the list for the next steps.

Usage: python select_anatomy.py <new folder>      creates <folder>/sel.json   (needs internet, no extra packages)
Then : python fetch_anatomy.py <folder>/sel.json <mesh folder> skin bones muscles blood stomach heart lungs liver eyes kidneys
       python build_body_3d.py <mesh folder> <HRA folder> <folder>/sel.json ../frontend/public/models/anatomy skin bones muscles blood stomach heart lungs liver eyes kidneys brain gut
The HRA folder holds the male organs of the Human Reference Atlas (https://humanatlas.io/3d-reference-library), renamed to
brain.glb, eye.glb, kidney.glb, colon.glb, smallint.glb.
"""
import json, os, re, sys, urllib.request

REPO = "Kevin-Mattheus-Moerman/BodyParts3D"
SKIP = re.compile(r"penis|prostate|testis|epididymis|deferent|seminal|sphincter", re.I)
BONE = r"bone|vertebra\b|atlas|^axis$|rib$|scapula|clavicle|humerus|radius$|ulna$|femur|tibia$|fibula|patella|phalanx|sacrum|coccyx|sternum|manubrium|xiphoid|mandible|maxilla|vomer|ethmoid|sphenoid|concha|calcaneus|talus|capitate|hamate|lunate|scaphoid|trapezium|trapezoid|triquetral|pisiform|tooth|costal cartilage|intervertebral disk"
GROUPS = [("skin", r"^skin$", None), ("bones", BONE, r"muscle|disk of$"), ("eyes", r"^eyeball|optic nerve|optic chiasm", None),
          ("heart", r"ventricle$|atrium$|^heart|auricle|wall of|interventricular septum|interatrial|coronary|cardiac vein|mitral|tricuspid valve|pulmonary valve|aortic valve", r"lateral ventricle|third|fourth|papillary"),
          ("blood", r"aorta|artery|vein|vena cava|arteries", r"coronary|cardiac"), ("lungs", r"lobe of (left |right )?lung|bronchus|trachea", None), ("liver", r"^liver|gallbladder", None),
          ("stomach", r"^stomach|esophagus|duodenum|pancreas", None), ("kidneys", r"kidney|ureter|urinary bladder|adrenal", None)]
OTHER = re.compile(r"ventricle|commissure|canal|colliculus|fornix|plexus|taenia|nucleus|pallidus|putamen|amygdala|hippocampus|optic|geniculate|stria|gland|thymus|valve|membrane|pineal|habenula|fossa|foramen|septum|lamina|body$|gingiva|ear$|capsule|peduncle|aqueduct|hypothal|duct|lobe|mouth|tongue|larynx|epiglottis|spinal cord|retinaculum|papillary|cartilage|chiasm|pharynx|tonsil|nerve", re.I)


def main(out):
    os.makedirs(out, exist_ok=True)
    read = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python"}), timeout=90).read().decode("utf-8", "ignore")
    files = {os.path.basename(x["path"])[:-4]: (x["path"], x["size"]) for x in json.loads(read(f"https://api.github.com/repos/{REPO}/git/trees/HEAD?recursive=1"))["tree"] if x["path"].endswith(".stl")}
    names = {}
    for n in ("composite_parts.txt", "conventional_part_of.txt", "parts_list_e.txt"):
        for line in read(f"https://raw.githubusercontent.com/{REPO}/HEAD/assets/BodyParts3D_data/{n}").splitlines():
            p = line.split("\t")
            for i in range(0, len(p) - 1, 2): names.setdefault(p[i].strip('"'), p[i + 1])
    used, sel = set(), {}
    for g, rx, no in GROUPS:
        sel[g] = [k for k in files if (n := names.get(k, "").replace(", nsn", "")) and k not in used and not SKIP.search(n) and re.search(rx, n, re.I) and not (no and re.search(no, n, re.I))]; used |= set(sel[g])
    sel["muscles"] = [k for k in files if k not in used and names.get(k) and not SKIP.search(names[k]) and not OTHER.search(names[k]) and not re.search("hair|intercostal|levatores|brow|lash", names[k])]
    json.dump({g: [[k, names[k], *files[k]] for k in ks] for g, ks in sel.items()}, open(f"{out}/sel.json", "w"))
    for g, ks in sel.items(): print(f"{g}: {len(ks)} scans, {sum(files[k][1] for k in ks) / 1e6:.0f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
