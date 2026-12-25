import asyncio
import json
import re
from collections.abc import AsyncGenerator
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import ChatMessage, KnowledgeChunk, Resource
from app.schemas import Source
from app.services.chunking import detect_topic
from app.services.embeddings import embedding_service
from app.services.vector_store import vector_store


@dataclass(frozen=True)
class RetrievedChunk:
    chunk: KnowledgeChunk
    resource: Resource
    score: float


INSUFFICIENT_CONTEXT_ANSWER = (
    "I do not have enough information in the uploaded academic resources to answer that. "
    "Please upload relevant notes or ask about a topic covered by the current materials."
)


class RAGService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = None
        if self.settings.openai_api_key:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=self.settings.openai_api_key)
            except Exception:
                self._client = None

    def retrieve(self, db: Session, question: str, top_k: int | None = None) -> list[RetrievedChunk]:
        limit = top_k or self.settings.rag_top_k
        query_vector = embedding_service.embed_query(question)
        matches = vector_store.query(query_vector, top_k=max(limit * 4, 12))
        candidate_scores: dict[int, float] = {}
        for match in matches:
            chunk_id = match.metadata.get("chunk_id")
            if chunk_id is None:
                continue
            if self.settings.openai_api_key and match.score >= self.settings.rag_min_score:
                candidate_scores[int(chunk_id)] = max(candidate_scores.get(int(chunk_id), 0.0), match.score)

        for chunk in db.query(KnowledgeChunk).all():
            lexical_score = self._lexical_score(question, chunk.content)
            if lexical_score >= 0.35:
                candidate_scores[chunk.id] = max(candidate_scores.get(chunk.id, 0.0), lexical_score)

        retrieved: list[RetrievedChunk] = []
        for chunk_id, score in candidate_scores.items():
            chunk = db.get(KnowledgeChunk, int(chunk_id))
            if chunk is None:
                continue
            resource = db.get(Resource, chunk.resource_id)
            if resource is None:
                continue
            retrieved.append(RetrievedChunk(chunk=chunk, resource=resource, score=score))
        retrieved.sort(key=lambda item: item.score, reverse=True)
        return retrieved[:limit]

    def answer(self, db: Session, user_id: int, question: str) -> tuple[str, list[Source], bool]:
        retrieved = self.retrieve(db, question)
        sources = [source_from_retrieved(item) for item in retrieved]
        grounded = bool(retrieved)
        if not grounded:
            answer = INSUFFICIENT_CONTEXT_ANSWER
        elif self._client is not None:
            answer = self._answer_with_openai(question, retrieved)
        else:
            answer = self._answer_extractively(question, retrieved)
        self._save_chat(db, user_id, question, answer, sources)
        return answer, sources, grounded

    async def stream_answer(
        self,
        db: Session,
        user_id: int,
        question: str,
    ) -> AsyncGenerator[str, None]:
        retrieved = self.retrieve(db, question)
        sources = [source_from_retrieved(item) for item in retrieved]
        yield sse("meta", {"sources": [source.model_dump() for source in sources], "grounded": bool(retrieved)})

        if not retrieved:
            for token in INSUFFICIENT_CONTEXT_ANSWER.split(" "):
                yield sse("token", {"token": token + " "})
                await asyncio.sleep(0.02)
            self._save_chat(db, user_id, question, INSUFFICIENT_CONTEXT_ANSWER, sources)
            yield sse("done", {})
            return

        if self._client is None:
            answer = self._answer_extractively(question, retrieved)
            for token in answer.split(" "):
                yield sse("token", {"token": token + " "})
                await asyncio.sleep(0.02)
            self._save_chat(db, user_id, question, answer, sources)
            yield sse("done", {})
            return

        answer_parts: list[str] = []
        try:
            messages = self._messages(question, retrieved)
            stream = self._client.chat.completions.create(
                model=self.settings.openai_chat_model,
                messages=messages,
                temperature=0.1,
                stream=True,
            )
            for event in stream:
                delta = event.choices[0].delta.content or ""
                if not delta:
                    continue
                answer_parts.append(delta)
                yield sse("token", {"token": delta})
            answer = "".join(answer_parts).strip()
        except Exception:
            answer = self._answer_extractively(question, retrieved)
            for token in answer.split(" "):
                yield sse("token", {"token": token + " "})
                await asyncio.sleep(0.02)

        self._save_chat(db, user_id, question, answer, sources)
        yield sse("done", {})

    def _answer_with_openai(self, question: str, retrieved: list[RetrievedChunk]) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self.settings.openai_chat_model,
                messages=self._messages(question, retrieved),
                temperature=0.1,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return self._answer_extractively(question, retrieved)

    def _messages(self, question: str, retrieved: list[RetrievedChunk]) -> list[dict[str, str]]:
        context = "\n\n".join(
            f"[Source {index}: {item.resource.title}, page {item.chunk.page_number or 'n/a'}, "
            f"topic {item.chunk.topic}]\n{item.chunk.content}"
            for index, item in enumerate(retrieved, start=1)
        )
        return [
            {
                "role": "system",
                "content": (
                    "You are PlacementBot for engineering placement preparation. "
                    "Answer ONLY from the supplied academic context. If the context does not contain the answer, "
                    f"reply exactly: {INSUFFICIENT_CONTEXT_ANSWER} "
                    "Use concise bullets when useful and cite source numbers like [Source 1]."
                ),
            },
            {"role": "user", "content": f"Academic context:\n{context}\n\nQuestion: {question}"},
        ]

    def _answer_extractively(self, question: str, retrieved: list[RetrievedChunk]) -> str:
        topic = detect_topic(question, default=retrieved[0].chunk.topic)
        selected = self._select_relevant_sentences(question, retrieved)
        lines = [f"Based on the uploaded material for {topic}:"]
        for index, sentence in enumerate(selected[:4], start=1):
            lines.append(f"{index}. {sentence}")
        lines.append("Sources: " + ", ".join(dict.fromkeys(item.resource.title for item in retrieved[:3])))
        return "\n".join(lines)

    def _select_relevant_sentences(self, question: str, retrieved: list[RetrievedChunk]) -> list[str]:
        query_terms = query_keywords(question)
        ranked: list[tuple[float, float, bool, int, str]] = []
        for item in retrieved:
            text = item.chunk.content.replace("\n", " ")
            sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if len(part.strip()) > 24]
            for sentence in sentences:
                sentence_terms = set(re.findall(r"[a-zA-Z0-9]+", sentence.lower()))
                overlap = len(query_terms & sentence_terms)
                answer_signal = 0.0
                lowered = sentence.lower()
                is_question_like = bool(re.match(r"^(what|why|how|when|compare|explain|describe|tell)\b", lowered))
                if is_question_like:
                    answer_signal -= 1.2
                if any(marker in lowered for marker in [" is ", " are ", " means ", " occurs ", " include "]):
                    answer_signal += 0.8
                ranked.append((overlap + answer_signal, item.score, is_question_like, overlap, sentence))
        ranked.sort(key=lambda entry: (entry[0], entry[1], len(entry[4])), reverse=True)
        non_question_answers = [
            sentence
            for _, _, is_question_like, term_overlap, sentence in ranked
            if term_overlap > 0 and not is_question_like
        ]
        selected = non_question_answers or [
            sentence for _, _, _, term_overlap, sentence in ranked if term_overlap > 0
        ]
        if selected:
            return list(dict.fromkeys(selected))
        return [item.chunk.content.replace("\n", " ")[:420].rsplit(" ", 1)[0] for item in retrieved[:3]]

    def _lexical_score(self, question: str, content: str) -> float:
        query_terms = query_keywords(question)
        if not query_terms:
            return 0.0
        content_terms = set(re.findall(r"[a-zA-Z0-9]+", content.lower()))
        return len(query_terms & content_terms) / len(query_terms)

    def _save_chat(self, db: Session, user_id: int, question: str, answer: str, sources: list[Source]) -> None:
        db.add(
            ChatMessage(
                user_id=user_id,
                question=question,
                answer=answer,
                sources_json=json.dumps([source.model_dump() for source in sources]),
            )
        )
        db.commit()


def source_from_retrieved(item: RetrievedChunk) -> Source:
    preview = item.chunk.content.replace("\n", " ")
    return Source(
        chunk_id=item.chunk.id,
        resource_id=item.resource.id,
        title=item.resource.title,
        subject=item.resource.subject,
        topic=item.chunk.topic,
        page_number=item.chunk.page_number,
        score=round(item.score, 4),
        preview=preview[:220],
    )


def sse(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


rag_service = RAGService()


def query_keywords(text: str) -> set[str]:
    stop_words = {
        "the",
        "and",
        "for",
        "from",
        "what",
        "why",
        "how",
        "are",
        "with",
        "that",
        "this",
        "explain",
        "describe",
        "tell",
        "compare",
        "difference",
        "between",
        "about",
        "into",
        "your",
        "give",
        "one",
        "each",
        "placement",
        "notes",
        "interview",
        "preparation",
        "using",
        "study",
        "material",
        "can",
        "question",
        "find",
        "source",
        "help",
        "review",
        "revision",
        "session",
        "does",
        "stand",
        "resolve",
        "filter",
        "calculated",
    }
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9]+", text.lower())
        if len(token) > 2 and token not in stop_words
    }
