import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import InterviewSession, User

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/{session_id}/finish")
def finish(session_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if session is None or session.user_id != current_user.id:
        raise HTTPException(404, "Interview not found")
    session.status = "completed"
    db.commit()
    return {"status": session.status, "score": session.score}


@router.get("/{session_id}/review")
def review(session_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if session is None or session.user_id != current_user.id:
        raise HTTPException(404, "Interview not found")
    return {"topic": session.topic, "score": session.score, "status": session.status,
            "transcript": json.loads(session.transcript_json or "[]"), "created_at": session.created_at}
