"""Prepare the isolated demo database for a hosted deployment.

The operation is idempotent: it creates the schema and seeds only when the
Demo database is empty. It never imports or touches production data.
"""
from pathlib import Path
import sys

SERVER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER_ROOT))

from sqlalchemy import func, select  # noqa: E402
from app.demo_store import demo_users, ensure_schema, get_engine, reset_and_seed  # noqa: E402


if __name__ == "__main__":
    ensure_schema()
    with get_engine().connect() as conn:
        count = conn.execute(select(func.count()).select_from(demo_users)).scalar_one()
    if count == 0:
        reset_and_seed()
        print("Demo database was empty; fictional seed data was created.")
    else:
        print(f"Demo database already contains {count} users; existing demo data was preserved.")
