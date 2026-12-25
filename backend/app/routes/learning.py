import json
import random
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.coding_bank import EXERCISES
from app.dependencies import get_current_user, require_admin
from app.learning_bank import QUESTIONS, public_bank
from app.models import InterviewSession, Progress, QuizAttempt, User

router = APIRouter(prefix="/learning", tags=["learning"])
TOPICS = list(dict.fromkeys(question[0] for question in QUESTIONS))


class CodingAnswer(BaseModel):
    exercise_id: int = Field(ge=0, lt=len(EXERCISES))
    answer: str = Field(min_length=1, max_length=100)


@router.get("/coding")
def coding_list(current_user: User = Depends(get_current_user)):
    return [{"id": index, "title": exercise["title"], "prompt": exercise["prompt"]}
            for index, exercise in enumerate(EXERCISES)]


@router.post("/coding/check")
def check_coding(payload: CodingAnswer, current_user: User = Depends(get_current_user)):
    exercise = EXERCISES[payload.exercise_id]
    return {"correct": payload.answer.strip() == exercise["answer"],
            "explanation": exercise["explanation"], "answer": exercise["answer"]}


class QuizSubmission(BaseModel):
    topic: str
    answers: dict[int, int] = Field(min_length=1, max_length=20)


@router.get("/topics")
def topics(current_user: User = Depends(get_current_user)):
    return TOPICS


@router.get("/quiz/{topic}")
def quiz(topic: str, current_user: User = Depends(get_current_user)):
    if topic not in TOPICS:
        raise HTTPException(404, "Topic not found")
    questions = public_bank(topic)
    return random.sample(questions, min(10, len(questions)))


@router.post("/quiz")
def submit_quiz(payload: QuizSubmission, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    expected = {item["id"] for item in public_bank(payload.topic)}
    required_count = min(10, len(expected))
    if not expected or not set(payload.answers).issubset(expected) or len(payload.answers) != required_count:
        raise HTTPException(400, "Submit the required number of questions for the selected topic")
    results = []
    for index, choice in payload.answers.items():
        topic, question, options, correct, explanation = QUESTIONS[index]
        if choice < 0 or choice >= len(options):
            raise HTTPException(400, "Invalid answer choice")
        results.append({"id": index, "correct": choice == correct, "correct_choice": correct, "explanation": explanation})
    correct_count = sum(result["correct"] for result in results)
    attempt = QuizAttempt(user_id=current_user.id, topic=payload.topic, answers_json=json.dumps(payload.answers),
                          correct_count=correct_count, total_count=len(results))
    db.add(attempt)
    progress = db.query(Progress).filter_by(user_id=current_user.id, topic=payload.topic).one_or_none()
    if progress is None:
        progress = Progress(user_id=current_user.id, topic=payload.topic)
        db.add(progress)
    accuracy = correct_count / len(results)
    progress.confidence_score = accuracy
    progress.weak_score = 1 - accuracy
    progress.completion_percent = max(progress.completion_percent or 0, accuracy * 100)
    progress.questions_asked = progress.questions_asked or 0
    db.commit()
    return {"correct": correct_count, "total": len(results), "results": results}


@router.get("/plan")
def study_plan(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    attempts = db.query(QuizAttempt).filter_by(user_id=current_user.id).order_by(QuizAttempt.id.desc()).all()
    latest = {}
    for attempt in attempts:
        latest.setdefault(attempt.topic, attempt.correct_count / attempt.total_count)
    ranked = sorted(TOPICS, key=lambda topic: latest.get(topic, -1))
    return [{"day": index + 1, "topic": topic, "accuracy": latest.get(topic),
             "activity": "Review notes and complete the topic quiz" if topic not in latest else "Review mistakes and retake the quiz"}
            for index, topic in enumerate(ranked[:7])]


@router.get("/history")
def history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    quizzes = db.query(QuizAttempt).filter_by(user_id=current_user.id).order_by(QuizAttempt.id.desc()).limit(50).all()
    interviews = db.query(InterviewSession).filter_by(user_id=current_user.id).order_by(InterviewSession.id.desc()).limit(50).all()
    return {
        "quizzes": [{"topic": item.topic, "correct": item.correct_count, "total": item.total_count,
                     "created_at": item.created_at} for item in quizzes],
        "interviews": [{"id": item.id, "topic": item.topic, "type": item.interview_type,
                        "score": item.score, "status": item.status, "created_at": item.created_at} for item in interviews],
    }


@router.get("/faculty")
def faculty(current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    students = db.query(User).filter_by(role="student").all()
    attempts = db.query(QuizAttempt).filter(QuizAttempt.created_at >= datetime.utcnow() - timedelta(days=30)).all()
    scores = defaultdict(list)
    for attempt in attempts:
        scores[attempt.topic].append(attempt.correct_count / attempt.total_count)
    return {
        "students": len(students),
        "recent_attempts": len(attempts),
        "topics": [{"topic": topic, "attempts": len(values), "accuracy": round(sum(values) / len(values) * 100, 1)}
                   for topic, values in sorted(scores.items())],
    }
