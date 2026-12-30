"""One-command start: creates a virtual environment, installs packages, checks the database, opens the app.

    python start.py            uses MySQL (backend/.env, or XAMPP's default root user and the nutrition database)
    python start.py --sqlite   quick demo without MySQL
"""
import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 or newer is needed. Download it from https://www.python.org/downloads/")
ROOT = Path(__file__).resolve().parent
BACK, VENV = ROOT / "backend", ROOT / "backend" / ".venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not PY.exists():
    print("Creating a virtual environment...")
    subprocess.check_call([sys.executable, "-m", "venv", str(VENV)])
stamp = VENV / "installed.txt"
need = (BACK / "requirements.txt").read_text()
if not stamp.exists() or stamp.read_text() != need:
    print("Installing packages (first time only, a few minutes)...")
    subprocess.check_call([str(PY), "-m", "pip", "install", "-q", "-r", str(BACK / "requirements.txt")])
    stamp.write_text(need)
env = dict(os.environ)
if "--sqlite" in sys.argv:
    env["DATABASE_URL"] = "sqlite:///nutrition.db"
test = "from app.core.database import engine; engine.connect().close()"
check = subprocess.run([str(PY), "-c", test], cwd=BACK, env=env, capture_output=True, text=True)
if check.returncode:
    err = check.stderr
    if "Unknown database" in err:
        why = "MySQL is running, but the database is missing. Import database/nutrition.sql in phpMyAdmin."
    elif "Access denied" in err:
        why = "MySQL refused the user name or password. Correct DATABASE_URL in backend/.env."
    elif "Can't connect" in err:
        why = "MySQL is not running. Start it in the XAMPP Control Panel."
    else:
        why = (err.strip().splitlines() or ["Unknown error"])[-1]
    sys.exit(f"The database cannot be reached. {why}\nTo try the app without MySQL: python start.py --sqlite")
print("\nOpen http://localhost:8000  (API documentation: http://localhost:8000/api/docs)\nPress Ctrl+C to stop.\n")
if "--no-browser" not in sys.argv:
    threading.Timer(5, webbrowser.open, ["http://localhost:8000"]).start()
try:
    subprocess.call([str(PY), "-m", "uvicorn", "app.main:app", "--host", "localhost", "--port", "8000"], cwd=BACK, env=env)
except KeyboardInterrupt:
    pass
