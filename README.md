# 3D AI Intelligent Nutrition Assistant

A university AI project: food analysis, an explainable expert system, search, planning, a chat assistant, photo recognition and a kitchen robot, with interactive 3D views of foods and the human body.

## Start the app

You need **Python 3.10 or newer**. The website is already built, so Node.js is not needed.

**With MySQL (XAMPP)**

1. Open the XAMPP Control Panel and start **MySQL** (start Apache too if you want phpMyAdmin).
2. Open <http://localhost/phpmyadmin>, choose **Import** on the home page, select `database/nutrition.sql` and press **Import**. The file creates the `nutrition` database, its 12 tables and the food data. Import it once: if the database already holds accounts, the import stops instead of overwriting them.
3. Double-click `start.bat` (or run `python start.py`). The first start installs packages and takes a few minutes.
4. Open <http://localhost:8000> and create an account.

The app uses XAMPP's default login: user `root`, no password, port 3306. For anything else, edit `DATABASE_URL` in `backend/.env` (copy `backend/.env.example` if the file is missing). Set your own password on any computer other people can reach.

**Quick demo, no database to install**

```
python start.py --sqlite
```

## Two views

| Address | Who it is for | What it shows |
|---|---|---|
| <http://localhost:8000> | Normal users | Saved conversations, the chat, and the 3D body that shows what each answer is about |
| <http://localhost:8000/lecturer> | Project demonstration | Every page, including the dashboard, planner, robot and AI lab |

The same account works in both. The address only changes what is shown; it is not a permission check.

## Five-minute demonstration of the full version

1. Open `/lecturer`, create an account and fill in **Profile**.
2. **AI assistant**: type `I ate 2 eggs and beans for lunch`, answer the question, then open "How I got this answer". Ask `What do carrots do in the body?` and reply `yes` to hear the explanation in 3D.
3. **3D body**: choose Muscles and Bones, and see them together.
4. **Food explorer**: turn a food, search `bananna`, upload a photo of an orange.
5. **Meal planner**: make a plan, replace one food, confirm breakfast, then send the robot.
6. **AI lab**: run each algorithm on your own input.

## The assistant

- Ask about carrots, bananas, salmon, milk and kidney beans in depth, about any of 21 nutrients, or about a part of the body. Nutrition values can be pasted in, for example `Protein 16.8 / 50 g`.
- An answer brings the parts of the body it is about into the 3D view, all together. The assistant then asks whether to explain the view. If you agree, it explains by voice, part by part, with written captions.
- The voice is the one installed in Windows or the browser. Without a voice, the captions run at reading speed.
- Every conversation is saved. **Create new** starts another one; the list on the left returns to any earlier one.
- The question model was trained for this project: `backend/train_model.py` trains it again. It runs on this computer and needs no internet.

## The design

- **Real foods.** All 83 foods can be turned in 3D on the **Food explorer** page. 52 of them use 3D scans of real food (most fruit, vegetables, meat, fish and bread). The other 31 were modelled for this project: grains, beans, seeds, leaves, drinks, beef, liver and similar foods. In the bowls of grains, beans and nuts, every piece fell into place in a physics simulation.
- **Stand-ins.** Four foods had no free scan of their own, so a close relative is shown: sea bream for tilapia, lamb for goat meat, cabbage leaves for kale, and green bananas for plantain. The nutrition values are always those of the named food.
- **The look** comes from a food photographer's studio and from the food label: blue studio paper, a soft lamp from the upper left, white sheets and heavy black type. The paper takes the colour of the food you ask about.
- **Movement.** On the login page foods fall onto the paper and can be pushed, picked up and thrown. In an explanation the food is eaten and the camera follows it through the body. Numbers roll, type stretches and answers are printed from the top. If you turned animations off in Windows, the app keeps still.
- **Graphics.** With a graphics chip, foods get studio light, reflections and shadows. Without one, the app draws lighter versions with the light already painted in, and the login page shows a photograph. This happens automatically.

## Tests

```
cd backend
.venv/bin/pip install -r requirements-dev.txt      (Windows: .venv\Scripts\pip)
.venv/bin/python -m pytest -q                      298 tests
.venv/bin/python evaluate.py                       numbers used in the report
```

Tests use the database `nutrition_test` and **delete its tables first**. Create it with `CREATE DATABASE nutrition_test CHARACTER SET utf8mb4;`, or set `TEST_DATABASE_URL=sqlite:///test.db`.

`tests/e2e_simple.py` (normal users) and `tests/e2e_browser.py` (full version) click through the running app. They need `pip install playwright` and `playwright install chromium`.

## Folders

| Folder | Content |
|---|---|
| `backend/app/modules` | One folder per feature and algorithm |
| `backend/app/data` | USDA food values, vision model, trained question model |
| `backend/tests` | Automated tests and test photos |
| `frontend/src` | React pages, 3D components |
| `tools` | Scripts that built the food data and the body from their sources |
| `tools/food3d` | Scripts that built the 3D foods, the food pictures, the kitchen and the robot (Python with Blender's `bpy` package) |
| `database` | MySQL file to import |
| `docs` | Report and diagrams |

API documentation: <http://localhost:8000/api/docs> while the app runs.

To change the website: `cd frontend`, `npm install`, `npm run dev`, and `npm run build` when finished.

## Data and model credits

| Item | Source and licence |
|---|---|
| Food values | USDA National Nutrient Database SR28, public domain |
| Human body | BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japan. Reduced in size, coloured and smoothed; the changed files keep the same licence. **Keep this credit.** |
| Brain, eyes, kidneys, intestines | Human Reference Atlas 3D Reference Object Library (HuBMAP), CC BY 4.0. Fitted into the body, reduced and coloured. **Keep this credit.** |
| Sentence encoder | all-MiniLM-L6-v2 (sentence-transformers), Apache 2.0 |
| Foods and furniture | 3D scans by OmniObject3D and by 37 authors on Sketchfab (CC BY 4.0), and by Poly Haven and ambientCG (CC0). Cleaned, made smaller and recoloured. Every author is named at <http://localhost:8000/credits>; the list is `frontend/src/credits.json`. **Keep this page.** |
| Robot, tableware, grains, beans and nuts | Made for this project, with photo textures from ambientCG (CC0) |
| Studio light | Studio Small 09, Poly Haven, CC0 |
| Typeface | Archivo by Omnibus-Type, SIL Open Font License 1.1 |
| Vision model | MobileNetV2 from the ONNX Model Zoo, Apache 2.0 |
| Test photos | ImageNet sample images, for testing only. Remove `backend/tests/photos` before you publish the code |

For education only. It does not give medical advice.
