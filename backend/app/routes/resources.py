from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models import KnowledgeChunk, Resource, User
from app.realtime.manager import manager
from app.schemas import ResourceOut
from app.services.chunking import split_into_chunks
from app.services.embeddings import embedding_service
from app.services.pdf_parser import extract_pages_from_upload
from app.services.vector_store import VectorRecord, vector_store

router = APIRouter(prefix="/resources", tags=["resources"])


@router.get("", response_model=list[ResourceOut])
def list_resources(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Resource]:
    return db.query(Resource).order_by(Resource.created_at.desc()).all()


@router.post("/upload", response_model=ResourceOut, status_code=status.HTTP_201_CREATED)
async def upload_resource(
    title: str = Form(...),
    subject: str = Form("General"),
    file: UploadFile = File(...),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Resource:
    settings = get_settings()
    safe_name = Path(file.filename or "resource.pdf").name.replace(" ", "_")
    destination = settings.upload_dir / f"{uuid4().hex}_{safe_name}"

    await manager.send_to_user(
        current_user.id,
        "resource.processing",
        {"title": title, "message": "Parsing and chunking resource"},
    )

    resource = Resource(
        title=title,
        subject=subject,
        original_filename=file.filename or "resource.pdf",
        file_path=str(destination),
        status="processing",
        uploader_id=current_user.id,
    )
    db.add(resource)
    db.commit()
    db.refresh(resource)

    try:
        pages = await extract_pages_from_upload(file, destination)
        chunks = split_into_chunks(pages, subject=subject)
        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No useful chunks could be extracted from this file",
            )

        db_chunks: list[KnowledgeChunk] = []
        for chunk in chunks:
            vector_id = f"resource-{resource.id}-chunk-{chunk.chunk_index}"
            db_chunk = KnowledgeChunk(
                resource_id=resource.id,
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                topic=chunk.topic,
                content=chunk.content,
                token_count=chunk.token_count,
                vector_id=vector_id,
            )
            db.add(db_chunk)
            db_chunks.append(db_chunk)
        db.commit()
        for db_chunk in db_chunks:
            db.refresh(db_chunk)

        vectors = embedding_service.embed_texts([chunk.content for chunk in db_chunks])
        vector_store.upsert(
            [
                VectorRecord(
                    id=db_chunk.vector_id,
                    values=vector,
                    metadata={
                        "chunk_id": db_chunk.id,
                        "resource_id": resource.id,
                        "topic": db_chunk.topic,
                        "title": resource.title,
                        "subject": resource.subject,
                        "page_number": db_chunk.page_number,
                    },
                )
                for db_chunk, vector in zip(db_chunks, vectors, strict=True)
            ]
        )

        resource.status = "ready"
        resource.chunk_count = len(db_chunks)
        db.commit()
        db.refresh(resource)
        await manager.send_to_user(
            current_user.id,
            "resource.ready",
            {"title": resource.title, "chunks": resource.chunk_count},
        )
        return resource
    except Exception:
        resource.status = "failed"
        db.commit()
        await manager.send_to_user(
            current_user.id,
            "resource.failed",
            {"title": resource.title, "message": "Ingestion failed. Check the file format."},
        )
        raise


@router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resource(
    resource_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    resource = db.get(Resource, resource_id)
    if resource is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    vector_store.delete_by_resource(resource_id)
    path = Path(resource.file_path)
    if path.exists():
        path.unlink()
    db.delete(resource)
    db.commit()


@router.post("/{resource_id}/reindex", response_model=ResourceOut)
def reindex_resource(
    resource_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Resource:
    resource = db.get(Resource, resource_id)
    if resource is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    chunks = list(resource.chunks)
    if not chunks:
        raise HTTPException(status_code=400, detail="Resource has no chunks to reindex")
    vectors = embedding_service.embed_texts([chunk.content for chunk in chunks])
    vector_store.upsert([
        VectorRecord(id=chunk.vector_id, values=vector, metadata={
            "chunk_id": chunk.id, "resource_id": resource.id, "topic": chunk.topic,
            "title": resource.title, "subject": resource.subject, "page_number": chunk.page_number,
        })
        for chunk, vector in zip(chunks, vectors, strict=True)
    ])
    resource.status = "ready"
    resource.chunk_count = len(chunks)
    db.commit()
    db.refresh(resource)
    return resource
