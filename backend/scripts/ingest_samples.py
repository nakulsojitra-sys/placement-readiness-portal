from pathlib import Path
import sys

from fastapi import UploadFile

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database import SessionLocal, init_db
from app.main import seed_demo_users
from app.models import Resource, User
from app.routes.resources import upload_resource

ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT / "sample_data"


async def main() -> None:
    init_db()
    seed_demo_users()
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@demo.com").one_or_none()
        if admin is None:
            raise SystemExit("Start the API once first so demo users are seeded.")

        for pdf_path in SAMPLE_DIR.glob("*.pdf"):
            exists = db.query(Resource).filter(Resource.original_filename == pdf_path.name).one_or_none()
            if exists:
                continue
            with pdf_path.open("rb") as handle:
                upload = UploadFile(filename=pdf_path.name, file=handle)
                await upload_resource(
                    title=pdf_path.stem.replace("_", " ").title(),
                    subject="Placement Preparation",
                    file=upload,
                    current_user=admin,
                    db=db,
                )
            print(f"Ingested {pdf_path.name}")
    finally:
        db.close()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
