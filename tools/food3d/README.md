# How the 3D foods were made

You do not need any of this to run the app: the finished models are in `frontend/public/models`. It is here so that every model can be checked, changed or built again.

1. **Sources.** Scans of real food go into `src/`, or into another folder named in `FOOD_SRC`:
   - `src/glb/<name>.glb`: the Sketchfab scans listed in `sources.json` with author, licence and link
   - `src/omni/<id>/Object.usd`: OmniObject3D scans, for example `tomato_026`
   - `src/ph/<name>/`: Poly Haven models as glTF, `src/acg/<name>/`: ambientCG textures as 2K JPG, `src/hdri/studio_small_09.hdr`: the studio light
2. **Build.** `python make.py mango avocado` makes the models and the pictures, `python hero.py out_hero` the falling foods of the login page (`--poster` makes its picture), `python kitchen.py out_kitchen` the kitchen, the robot and the box. Needs Python 3.11 with `pip install bpy==5.0.1 numpy scipy`.
3. **Bring them into the website.** `node pack.mjs out ../../frontend/public`, then `python pictures.py out`, then `python credits.py out out_hero out_kitchen`.

| File | Content |
|---|---|
| `kit.py` | Loading and cleaning scans, physics, soft shadows, pictures, export |
| `scanned.py` | Foods from scans |
| `grown.py` | Beans, grains, seeds, nuts and leaves, modelled piece by piece and poured into a bowl by physics |
| `dishes.py` | Drinks, dairy, meat dishes, flour, sweets and tinned fish |
| `tableware.py` | Bowls, plates, glasses, boards |
