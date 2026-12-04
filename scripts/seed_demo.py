from pathlib import Path
import sys

SERVER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER_ROOT))

from app.demo_store import reset_and_seed  # noqa: E402


if __name__ == "__main__":
    reset_and_seed()
    print("Demo database reset and seeded with fictional review data.")
