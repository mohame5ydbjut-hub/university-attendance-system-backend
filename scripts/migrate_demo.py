from pathlib import Path
import sys

SERVER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER_ROOT))

from app.demo_store import ensure_schema  # noqa: E402


if __name__ == "__main__":
    ensure_schema()
    print("Demo database schema is ready.")
