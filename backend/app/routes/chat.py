from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import ChatRequest, ChatResponse
from app.services.chunking import detect_topic
from app.services.progress import record_learning_event
from app.services.rag import rag_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/ask", response_model=ChatResponse)
def ask(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChatResponse:
    answer, sources, grounded = rag_service.answer(db, current_user.id, payload.question)
    topic = payload.topic_hint or (sources[0].topic if sources else detect_topic(payload.question))
    if grounded:
        record_learning_event(db, current_user.id, topic)
    return ChatResponse(answer=answer, sources=sources, grounded=grounded)


@router.post("/stream")
async def stream(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    async def event_generator():
        async for event in rag_service.stream_answer(db, current_user.id, payload.question):
            yield event
        retrieved = rag_service.retrieve(db, payload.question, top_k=1)
        if retrieved:
            answer_topic = payload.topic_hint or retrieved[0].chunk.topic or detect_topic(payload.question)
            record_learning_event(db, current_user.id, answer_topic)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
