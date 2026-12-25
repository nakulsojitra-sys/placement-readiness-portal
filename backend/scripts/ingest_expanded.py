import asyncio
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from fastapi import UploadFile

from app.database import SessionLocal, init_db
from app.main import seed_demo_users
from app.models import Resource, User
from app.routes.resources import upload_resource


async def main():
    init_db()
    seed_demo_users()
    source = BACKEND.parent / "sample_data" / "expanded_notes.md"
    with SessionLocal() as db:
        admin = db.query(User).filter_by(email="admin@demo.com").one()
        sections = source.read_text(encoding="utf-8").split("\n## ")[1:]
        for section in sections:
            topic, _, content = section.partition("\n")
            title = f"Placement notes - {topic}"
            if db.query(Resource).filter_by(title=title).first():
                continue
            from io import BytesIO

            upload = UploadFile(filename=f"{topic.replace(' ', '_')}.md",
                                file=BytesIO((topic + "\n\n" + content).encode("utf-8")))
            await upload_resource(title=title, subject=topic, file=upload, current_user=admin, db=db)
            print(f"Indexed {topic}")


if __name__ == "__main__":
    asyncio.run(main())
