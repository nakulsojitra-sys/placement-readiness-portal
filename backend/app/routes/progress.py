from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import InterviewSession, Progress, QuizAttempt, Resource, User
from app.schemas import DashboardOut, ProgressOut, ResourceOut, TopicProgressUpdate

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("/dashboard", response_model=DashboardOut)
def dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardOut:
    progress = (
        db.query(Progress)
        .filter(Progress.user_id == current_user.id)
        .order_by(Progress.updated_at.desc())
        .all()
    )
    recent_resources = db.query(Resource).order_by(Resource.created_at.desc()).limit(5).all()

    total_topics = max(len(progress), 1)
    completed_topics = sum(1 for item in progress if item.completion_percent >= 80)
    avg_completion = sum(item.completion_percent for item in progress) / total_topics
    avg_confidence = sum(item.confidence_score for item in progress) / total_topics
    attempts = db.query(QuizAttempt).filter_by(user_id=current_user.id).order_by(QuizAttempt.id.desc()).all()
    latest_scores = {}
    for attempt in attempts:
        latest_scores.setdefault(attempt.topic, 100 * attempt.correct_count / attempt.total_count)
    interviews = db.query(InterviewSession).filter_by(user_id=current_user.id, status="completed").all()
    scores = list(latest_scores.values()) + [item.score for item in interviews if json_has_feedback(item)]
    readiness = round(sum(scores) / len(scores), 1) if scores else 0.0
    weak_topics = sorted(progress, key=lambda item: item.weak_score, reverse=True)[:4]

    return DashboardOut(
        readiness_score=readiness,
        completed_topics=completed_topics,
        total_topics=total_topics,
        weak_topics=[ProgressOut.model_validate(item) for item in weak_topics],
        progress=[ProgressOut.model_validate(item) for item in progress],
        recent_resources=[ResourceOut.model_validate(item) for item in recent_resources],
    )


def json_has_feedback(session: InterviewSession) -> bool:
    import json

    return any(entry.get("role") == "feedback" for entry in json.loads(session.transcript_json or "[]"))


@router.get("/topics", response_model=list[ProgressOut])
def topics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Progress]:
    return (
        db.query(Progress)
        .filter(Progress.user_id == current_user.id)
        .order_by(Progress.topic.asc())
        .all()
    )


@router.put("/topics/{topic}", response_model=ProgressOut)
def update_topic(
    topic: str,
    payload: TopicProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Progress:
    progress = (
        db.query(Progress)
        .filter(Progress.user_id == current_user.id, Progress.topic == topic)
        .one_or_none()
    )
    if progress is None:
        progress = Progress(user_id=current_user.id, topic=topic)
        db.add(progress)
    progress.completion_percent = payload.completion_percent
    progress.confidence_score = payload.confidence_score
    progress.weak_score = max(0.0, 1.0 - payload.confidence_score)
    db.commit()
    db.refresh(progress)
    return progress


@router.delete("/topics/{topic}", status_code=status.HTTP_204_NO_CONTENT)
def reset_topic(
    topic: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    progress = (
        db.query(Progress)
        .filter(Progress.user_id == current_user.id, Progress.topic == topic)
        .one_or_none()
    )
    if progress is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic progress not found")
    db.delete(progress)
    db.commit()
