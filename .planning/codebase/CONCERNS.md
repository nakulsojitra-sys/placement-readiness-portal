# Concerns

## Testing Gaps
- **Critical**: Total lack of automated tests. This makes refactoring and scaling dangerous as regressions cannot be caught automatically.

## Performance & Scalability
- **PDF Ingestion**: Large PDFs are processed synchronously. This can block the main thread and lead to timeouts in the API. Background processing (e.g., Celery, Redis Queue) is recommended.
- **Local Vector Store**: The `LocalVectorStore` reads and writes the entire knowledge base to a JSON file on every update. This will not scale beyond a few small PDFs and lacks efficient indexing.

## Data Integrity
- **Demo Mode Seeding**: Demo users and progress are seeded on every startup, which could lead to duplicates or state reset if not carefully managed (though current logic uses `_ensure_user` to mitigate duplicates).
- **Concurrency**: While `LocalVectorStore` uses a threading Lock, it's not suitable for multiple worker processes (Uvicorn `--workers > 1`) as they would have separate locks but write to the same file.

## Security
- **Production Readiness**: The project relies on `.env` files which must be carefully managed. `DEMO_MODE` must be explicitly disabled in production to prevent hardcoded credential usage.
