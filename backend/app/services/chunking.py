import re
from dataclasses import dataclass


TOPIC_KEYWORDS = {
    "Data Structures": ["array", "linked list", "stack", "queue", "tree", "graph", "hash", "heap"],
    "Algorithms": ["sort", "search", "complexity", "dynamic programming", "greedy", "recursion"],
    "Database Management": ["sql", "normalization", "transaction", "index", "join", "acid", "database"],
    "Operating Systems": ["process", "thread", "deadlock", "memory", "paging", "scheduling", "semaphore"],
    "Computer Networks": ["tcp", "udp", "ip", "routing", "http", "dns", "osi", "network"],
    "Object Oriented Programming": ["class", "object", "inheritance", "polymorphism", "encapsulation"],
    "Aptitude": ["percentage", "ratio", "profit", "loss", "time", "work", "probability"],
    "HR Interview": ["strength", "weakness", "team", "leadership", "conflict", "career"],
}


@dataclass(frozen=True)
class PageText:
    page_number: int
    text: str


@dataclass(frozen=True)
class TextChunk:
    chunk_index: int
    page_number: int | None
    topic: str
    content: str
    token_count: int


def normalize_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def detect_topic(text: str, default: str = "General") -> str:
    sample = text[:1200].lower()
    scores = {
        topic: sum(1 for keyword in keywords if keyword in sample)
        for topic, keywords in TOPIC_KEYWORDS.items()
    }
    topic, score = max(scores.items(), key=lambda item: item[1])
    return topic if score > 0 else default


def split_into_chunks(
    pages: list[PageText],
    subject: str,
    target_chars: int = 2600,
    overlap_chars: int = 350,
) -> list[TextChunk]:
    chunks: list[TextChunk] = []
    current_parts: list[str] = []
    current_page: int | None = None
    chunk_index = 0

    def flush() -> None:
        nonlocal chunk_index, current_parts, current_page
        content = normalize_text("\n\n".join(current_parts))
        if len(content) < 80:
            current_parts = []
            return
        chunks.append(
            TextChunk(
                chunk_index=chunk_index,
                page_number=current_page,
                topic=detect_topic(content, default=subject or "General"),
                content=content,
                token_count=estimate_tokens(content),
            )
        )
        chunk_index += 1
        overlap = content[-overlap_chars:] if overlap_chars > 0 else ""
        current_parts = [overlap] if overlap else []

    for page in pages:
        page_text = normalize_text(page.text)
        if not page_text:
            continue
        paragraphs = [part.strip() for part in re.split(r"\n\s*\n", page_text) if part.strip()]
        for paragraph in paragraphs:
            if current_page is None:
                current_page = page.page_number
            current_size = sum(len(part) for part in current_parts)
            if current_parts and current_size + len(paragraph) > target_chars:
                flush()
                current_page = page.page_number
            current_parts.append(paragraph)

            while sum(len(part) for part in current_parts) > target_chars * 1.45:
                combined = normalize_text("\n\n".join(current_parts))
                midpoint = combined.rfind(". ", 0, target_chars)
                midpoint = midpoint if midpoint > target_chars // 2 else target_chars
                head = combined[:midpoint].strip()
                tail = combined[max(0, midpoint - overlap_chars) :].strip()
                chunks.append(
                    TextChunk(
                        chunk_index=chunk_index,
                        page_number=current_page,
                        topic=detect_topic(head, default=subject or "General"),
                        content=head,
                        token_count=estimate_tokens(head),
                    )
                )
                chunk_index += 1
                current_parts = [tail]
                current_page = page.page_number

    if current_parts:
        flush()
    return chunks
