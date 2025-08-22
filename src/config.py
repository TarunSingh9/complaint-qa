# src/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Try to detect the project root (folder that contains 'src' and 'data')
_THIS = Path(__file__).resolve()
_PROJECT_ROOT: Path | None = None
for p in [_THIS.parent, *_THIS.parents]:
    if (p / "src").exists() and (p / "data").exists():
        _PROJECT_ROOT = p
        break
if _PROJECT_ROOT is None:
    _PROJECT_ROOT = Path.cwd()  # fallback

# Load .env explicitly from data/.env (don’t rely on CWD)
load_dotenv(_PROJECT_ROOT / "data" / ".env")

def _resolve_path(p: str | None) -> str:
    """
    Resolve p to an absolute path. If p is relative, treat it as relative to project root.
    """
    if not p:
        return str((_PROJECT_ROOT / "data" / "Complaint Register.xlsx").resolve())
    pp = Path(p)
    if pp.is_absolute():
        return str(pp)
    return str((_PROJECT_ROOT / p).resolve())

class Settings:
    MYSQL = {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "database": os.getenv("MYSQL_DB", "complaintdb"),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", "Abmk@003"),
    }
    EXCEL_PATH = _resolve_path(os.getenv("EXCEL_PATH", "data/Complaint Register.xlsx"))
    PROJECT_ROOT = _PROJECT_ROOT

settings = Settings()

