from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import SearchRequest, SearchResult
from app.services.rag import rag_service, source_from_retrieved

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=list[SearchResult])
def semantic_search(
    payload: SearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SearchResult]:
    matches = rag_service.retrieve(db, payload.query, top_k=payload.top_k)
    return [
        SearchResult(content=match.chunk.content, source=source_from_retrieved(match))
        for match in matches
    ]
