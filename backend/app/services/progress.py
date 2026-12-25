from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Progress


def record_learning_event(db: Session, user_id: int, topic: str, confidence_delta: float = 0.03) -> Progress:
    progress = (
        db.query(Progress)
        .filter(Progress.user_id == user_id, Progress.topic == topic)
        .one_or_none()
    )
    if progress is None:
        progress = Progress(user_id=user_id, topic=topic, completion_percent=8.0)
        db.add(progress)

    progress.questions_asked += 1
    progress.completion_percent = min(100.0, progress.completion_percent + 4.0)
    progress.confidence_score = max(0.0, min(1.0, progress.confidence_score + confidence_delta))
    progress.weak_score = max(0.0, 1.0 - progress.confidence_score)
    progress.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(progress)
    return progress
