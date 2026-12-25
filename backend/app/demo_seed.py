"""Seed bundled study material for ephemeral hosted demonstrations."""

from pathlib import Path

from app.config import get_settings
from app.database import SessionLocal
from app.models import KnowledgeChunk, Resource, User
from app.services.chunking import PageText, split_into_chunks


def seed_demo_resources() -> None:
    db = SessionLocal()
    try:
        if db.query(Resource).filter_by(original_filename="placement-study-notes.md").first():
            return
        admin = db.query(User).filter_by(email="admin@demo.com").one()
        notes = Path(__file__).with_name("demo_notes.md")
        content = notes.read_text(encoding="utf-8")
        destination = get_settings().upload_dir / "placement-study-notes.md"
        destination.write_text(content, encoding="utf-8")
        resource = Resource(
            title="Placement Study Notes", subject="Placement Preparation",
            original_filename=destination.name, file_path=str(destination),
            status="processing", uploader_id=admin.id,
        )
        db.add(resource)
        db.flush()
        chunks = split_into_chunks([PageText(1, content)], subject=resource.subject)
        for chunk in chunks:
            db.add(KnowledgeChunk(
                resource_id=resource.id, chunk_index=chunk.chunk_index,
                page_number=chunk.page_number, topic=chunk.topic, content=chunk.content,
                token_count=chunk.token_count, vector_id=f"resource-{resource.id}-chunk-{chunk.chunk_index}",
            ))
        resource.status = "ready"
        resource.chunk_count = len(chunks)
        db.commit()
    finally:
        db.close()
