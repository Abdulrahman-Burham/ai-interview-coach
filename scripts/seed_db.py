"""Initialize database tables and seed default job roles."""

from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database.seed import seed_job_roles
from app.database.session import SessionLocal, init_db


def main():
    init_db()
    db = SessionLocal()
    try:
        added = seed_job_roles(db)
        print(f"Database initialized. Added {added} job role(s).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
