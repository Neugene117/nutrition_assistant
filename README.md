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
| <http://localhost:8000> | Normal users | One screen: ask questions, with the 3D body beside it |
| <http://localhost:8000/lecturer> | Project demonstration | Every page, including the dashboard, planner, robot and AI lab |

The same account works in both. The address only changes what is shown; it is not a permission check.

## Five-minute demonstration of the full version

1. Open `/lecturer`, create an account and fill in **Profile**.
2. **AI assistant**: type `I ate 2 eggs and beans for lunch`, answer the question, then open "How I got this answer".
3. **3D body**: click the heart, then choose Muscles and Skeleton.
4. **Food explorer**: turn a food, search `bananna`, upload a photo of an orange.
5. **Meal planner**: make a plan, replace one food, confirm breakfast, then send the robot.
6. **AI lab**: run each algorithm on your own input.

## Tests

```
cd backend
.venv/bin/pip install -r requirements-dev.txt      (Windows: .venv\Scripts\pip)
.venv/bin/python -m pytest -q                      247 tests
.venv/bin/python evaluate.py                       numbers used in the report
```

Tests use the database `nutrition_test` and **delete its tables first**. Create it with `CREATE DATABASE nutrition_test CHARACTER SET utf8mb4;`, or set `TEST_DATABASE_URL=sqlite:///test.db`.

`tests/e2e_browser.py` clicks through the running app. It needs `pip install playwright` and `playwright install chromium`.

## Folders

| Folder | Content |
|---|---|
| `backend/app/modules` | One folder per feature and algorithm |
| `backend/app/data` | USDA food values, vision model |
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
| Human body | BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japan. Reduced in size; the changed files keep the same licence. **Keep this credit.** |
| Food models | Kenney Food Kit, CC0. Others are made in code |
| Robot | RobotExpressive by Tomás Laulhé, modifications by Don McCurdy, CC0 |
| Vision model | MobileNetV2 from the ONNX Model Zoo, Apache 2.0 |
| Test photos | ImageNet sample images, for testing only. Remove `backend/tests/photos` before you publish the code |

For education only. It does not give medical advice.
