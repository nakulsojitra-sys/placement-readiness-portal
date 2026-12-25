import json
import re
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import InterviewSession
from app.services.rag import rag_service


TECHNICAL_FALLBACKS = {
    "Data Structures": "Explain the difference between a stack and a queue, then give one placement-style use case for each.",
    "Database Management": "Explain normalization and why it reduces anomalies in relational databases.",
    "Operating Systems": "What is a deadlock, and what are the four necessary conditions for it?",
    "Computer Networks": "Compare TCP and UDP for reliability, ordering, and use cases.",
    "Aptitude": "Walk me through how you would solve a time and work problem under exam pressure.",
}

HR_FALLBACK = "Tell me about yourself in a way that connects your engineering projects to the role you want."


@dataclass(frozen=True)
class InterviewEvaluation:
    feedback: str
    score: float
    next_question: str


class InterviewService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = None
        if self.settings.openai_api_key:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=self.settings.openai_api_key)
            except Exception:
                self._client = None

    def start(self, db: Session, user_id: int, interview_type: str, topic: str) -> InterviewSession:
        question = self._first_question(db, interview_type, topic)
        session = InterviewSession(
            user_id=user_id,
            interview_type=interview_type,
            topic=topic,
            current_question=question,
            transcript_json=json.dumps([{"role": "interviewer", "content": question}]),
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    def respond(self, db: Session, session: InterviewSession, answer: str) -> InterviewEvaluation:
        evaluation = self._evaluate(db, session, answer)
        transcript = json.loads(session.transcript_json or "[]")
        transcript.extend(
            [
                {"role": "student", "content": answer},
                {"role": "feedback", "content": evaluation.feedback, "score": evaluation.score},
                {"role": "interviewer", "content": evaluation.next_question},
            ]
        )
        session.transcript_json = json.dumps(transcript)
        scores = [float(entry["score"]) for entry in transcript if entry["role"] == "feedback"]
        session.score = round(sum(scores) / len(scores), 2)
        session.current_question = evaluation.next_question
        db.commit()
        db.refresh(session)
        return evaluation

    def _first_question(self, db: Session, interview_type: str, topic: str) -> str:
        if interview_type == "hr":
            return HR_FALLBACK
        retrieved = rag_service.retrieve(db, f"important interview question about {topic}", top_k=1)
        if retrieved:
            return f"From {retrieved[0].resource.title}: explain {retrieved[0].chunk.topic} using an example."
        return TECHNICAL_FALLBACKS.get(topic, f"Explain the most important concept you know in {topic}.")

    def _evaluate(self, db: Session, session: InterviewSession, answer: str) -> InterviewEvaluation:
        if self._client is not None:
            try:
                return self._evaluate_with_openai(session, answer)
            except Exception:
                pass
        return self._evaluate_locally(session, answer)

    def _evaluate_with_openai(self, session: InterviewSession, answer: str) -> InterviewEvaluation:
        prompt = (
            "You are an interviewer for engineering placements. Return compact JSON with keys "
            "feedback, score, next_question. Score is 0-100. Give direct improvement advice.\n\n"
            f"Interview type: {session.interview_type}\nTopic: {session.topic}\n"
            f"Question: {session.current_question}\nStudent answer: {answer}"
        )
        response = self._client.chat.completions.create(
            model=self.settings.openai_chat_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content)
        return InterviewEvaluation(
            feedback=str(data.get("feedback", "Good attempt. Add more structure and examples.")),
            score=float(data.get("score", 65)),
            next_question=str(data.get("next_question", self._next_question(session))),
        )

    def _evaluate_locally(self, session: InterviewSession, answer: str) -> InterviewEvaluation:
        words = re.findall(r"\b\w+\b", answer.lower())
        markers = (
            {"situation", "task", "action", "result", "team", "project", "learned"}
            if session.interview_type == "hr"
            else {"because", "example", "complexity", "uses", "works", "requires", "time", "space"}
        )
        structure = min(len(words) / 35, 1) * 40
        detail = min(len(set(words) & markers) / 3, 1) * 35
        topic_terms = set(re.findall(r"\w+", session.topic.lower())) - {"and", "the"}
        relevance = min(len(set(words) & topic_terms), 1) * 25 if session.interview_type != "hr" else 25
        score = round(structure + detail + relevance, 1)
        feedback = "Practice score based on response structure and detail. "
        feedback += ("Add a specific example and explain the outcome." if detail < 25
                     else "Review the technical accuracy and keep your example concise.")
        return InterviewEvaluation(feedback=feedback, score=round(score, 1), next_question=self._next_question(session))

    def _next_question(self, session: InterviewSession) -> str:
        if session.interview_type == "hr":
            return "Describe a time you handled conflict in a team project. What did you do and what changed?"
        return f"Now solve a practical scenario: how would you apply {session.topic} in a real project or coding round?"


interview_service = InterviewService()
