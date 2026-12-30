"""Application settings, read from environment variables or backend/.env."""
import os
import secrets
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]  # backend/
DATA = Path(__file__).resolve().parents[1] / "data"


def _load_env_file():
    f = BASE / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_env_file()


def _secret() -> str:
    """Use JWT_SECRET if given; otherwise create one once and keep it in a private local file."""
    if os.getenv("JWT_SECRET"):
        return os.environ["JWT_SECRET"]
    f = BASE / ".jwt_secret"
    if not f.exists():
        f.write_text(secrets.token_hex(32))
        try:
            f.chmod(0o600)
        except OSError:
            pass
    return f.read_text().strip()


DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:@127.0.0.1:3306/nutrition?charset=utf8mb4")
JWT_SECRET = _secret()
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "24"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
FRONTEND_DIST = Path(os.getenv("FRONTEND_DIST", BASE.parent / "frontend" / "dist"))
MAX_UPLOAD_MB = 6
