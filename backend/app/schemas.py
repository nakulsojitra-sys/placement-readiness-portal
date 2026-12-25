from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=6, max_length=128)
    role: str = Field(default="student", pattern="^(student|admin)$")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ResourceOut(BaseModel):
    id: int
    title: str
    subject: str
    original_filename: str
    status: str
    chunk_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Source(BaseModel):
    chunk_id: int
    resource_id: int
    title: str
    subject: str
    topic: str
    page_number: int | None = None
    score: float
    preview: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    topic_hint: str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    grounded: bool


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=12)


class SearchResult(BaseModel):
    content: str
    source: Source


class ProgressOut(BaseModel):
    topic: str
    completion_percent: float
    confidence_score: float
    questions_asked: int
    weak_score: float
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TopicProgressUpdate(BaseModel):
    completion_percent: float = Field(ge=0, le=100)
    confidence_score: float = Field(ge=0, le=1)


class DashboardOut(BaseModel):
    readiness_score: float
    completed_topics: int
    total_topics: int
    weak_topics: list[ProgressOut]
    progress: list[ProgressOut]
    recent_resources: list[ResourceOut]


class InterviewStartRequest(BaseModel):
    interview_type: str = Field(default="technical", pattern="^(technical|hr)$")
    topic: str = Field(default="Data Structures", max_length=160)


class InterviewResponseRequest(BaseModel):
    session_id: int
    answer: str = Field(min_length=1, max_length=3000)


class InterviewTurnOut(BaseModel):
    session_id: int
    question: str
    feedback: str
    score: float
    status: str
