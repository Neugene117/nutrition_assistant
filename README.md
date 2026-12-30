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
- A computer without a suitable graphics card gets a lighter version of the 3D models automatically, and the picture is less sharp.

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
| `tools` | Scripts that built the food data and 3D models from their sources |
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
| Food models | Kenney Food Kit, CC0. Others are made in code |
| Robot | RobotExpressive by Tomás Laulhé, modifications by Don McCurdy, CC0 |
| Vision model | MobileNetV2 from the ONNX Model Zoo, Apache 2.0 |
| Test photos | ImageNet sample images, for testing only. Remove `backend/tests/photos` before you publish the code |

For education only. It does not give medical advice.
