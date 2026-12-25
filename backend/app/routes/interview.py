from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import InterviewSession, User
from app.schemas import InterviewResponseRequest, InterviewStartRequest, InterviewTurnOut
from app.services.interview import interview_service
from app.services.progress import record_learning_event

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/start", response_model=InterviewTurnOut)
def start_interview(
    payload: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InterviewTurnOut:
    session = interview_service.start(db, current_user.id, payload.interview_type, payload.topic)
    return InterviewTurnOut(
        session_id=session.id,
        question=session.current_question,
        feedback="Interview started. Answer naturally, then review the scoring feedback.",
        score=session.score,
        status=session.status,
    )


@router.post("/respond", response_model=InterviewTurnOut)
def respond(
    payload: InterviewResponseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InterviewTurnOut:
    session = db.get(InterviewSession, payload.session_id)
    if session is None or session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interview session not found")
    if session.status != "active":
        raise HTTPException(status_code=400, detail="Interview has already ended")
    evaluation = interview_service.respond(db, session, payload.answer)
    record_learning_event(db, current_user.id, session.topic, confidence_delta=0.04)
    return InterviewTurnOut(
        session_id=session.id,
        question=evaluation.next_question,
        feedback=evaluation.feedback,
        score=evaluation.score,
        status=session.status,
    )
