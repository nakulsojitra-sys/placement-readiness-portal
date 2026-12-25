from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal, init_db
from app.models import Progress, User
from app.routes import auth, chat, interview, interview_history, learning, notifications, progress, resources, search
from app.security import hash_password


settings = get_settings()
app = FastAPI(title=settings.project_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(resources.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(progress.router, prefix="/api")
app.include_router(interview.router, prefix="/api")
app.include_router(interview_history.router, prefix="/api")
app.include_router(learning.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    if settings.demo_mode:
        seed_demo_users()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.project_name}


def seed_demo_users() -> None:
    db = SessionLocal()
    try:
        student = _ensure_user(db, "student@demo.com", "Demo Student", "student")
        admin = _ensure_user(db, "admin@demo.com", "Demo Admin", "admin")
        db.commit()
        _seed_progress(db, student.id)
        _seed_progress(db, admin.id)
    finally:
        db.close()


def _ensure_user(db: Session, email: str, full_name: str, role: str) -> User:
    user = db.query(User).filter(User.email == email).one_or_none()
    if user:
        return user
    user = User(
        email=email,
        full_name=full_name,
        role=role,
        hashed_password=hash_password("password123"),
    )
    db.add(user)
    db.flush()
    return user


def _seed_progress(db: Session, user_id: int) -> None:
    topics = [
        ("Data Structures", 64, 0.68),
        ("Database Management", 48, 0.52),
        ("Operating Systems", 36, 0.46),
        ("Computer Networks", 28, 0.42),
        ("Aptitude", 72, 0.71),
    ]
    for topic, completion, confidence in topics:
        exists = db.query(Progress).filter(Progress.user_id == user_id, Progress.topic == topic).one_or_none()
        if exists:
            continue
        db.add(
            Progress(
                user_id=user_id,
                topic=topic,
                completion_percent=completion,
                confidence_score=confidence,
                weak_score=1.0 - confidence,
                questions_asked=max(1, int(completion // 12)),
            )
        )
    db.commit()
