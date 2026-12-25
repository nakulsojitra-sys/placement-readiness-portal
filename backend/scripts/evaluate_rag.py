import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.services.rag import rag_service

CASES = [
    ("What is LIFO in a stack?", "stack"),
    ("How does breadth-first search find shortest paths?", "breadth"),
    ("What is binary search complexity?", "binary search"),
    ("How does merge sort work?", "merge sort"),
    ("What does ACID stand for?", "acid"),
    ("What is normalization?", "normalization"),
    ("What does HAVING filter?", "having"),
    ("What are deadlock conditions?", "deadlock"),
    ("What is Round Robin scheduling?", "round robin"),
    ("Compare TCP and UDP.", "tcp"),
    ("What does DNS resolve?", "dns"),
    ("What is encapsulation?", "encapsulation"),
    ("How is percentage increase calculated?", "percentage"),
    ("How does STAR structure an interview answer?", "star"),
]
UNSUPPORTED = ["What is the orbital period of Neptune?", "Describe the breeding cycle of orchids."]

PARAPHRASES = (
    "{}",
    "In my placement notes, {}",
    "For interview preparation, {}",
    "Using the study material, {}",
    "Can you explain this question: {}",
    "Find a source for this question: {}",
    "Help me review this: {}",
    "For a revision session, {}",
)

with SessionLocal() as db:
    hits = 0
    total = 0
    for question, expected in CASES:
        for template in PARAPHRASES:
            query = template.format(question)
            sources = rag_service.retrieve(db, query)
            matched = any(expected in item.chunk.content.lower() for item in sources)
            hits += matched
            total += 1
            if not matched:
                print(f"MISS {query}")
    print(f"Source keyword recall: {hits}/{total} ({hits / total:.0%})")
    print(f"Coverage: {len(CASES)} distinct questions with {len(PARAPHRASES)} prompt variations each")
    for question in UNSUPPORTED:
        print(f"Unsupported query: {question} | retrieved {len(rag_service.retrieve(db, question))} chunks")
    print("Review answer correctness and unsupported claims separately.")
