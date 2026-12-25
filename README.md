# Placement Readiness Portal

An AI-powered full-stack portal for engineering students to prepare for placements with PDF ingestion, RAG Q&A, progress analytics, and AI mock interviews.

## Architecture

```mermaid
flowchart LR
  Student["Student / Admin"] --> React["React + Tailwind Frontend"]
  React -->|JWT REST APIs| FastAPI["FastAPI Backend"]
  React -->|SSE streaming| ChatStream["Streaming Chat Endpoint"]
  React -->|WebSocket| Notifications["Realtime Notifications"]
  FastAPI --> MySQL["MySQL: users, resources, progress"]
  FastAPI --> Parser["PDF Parser: PyMuPDF"]
  Parser --> Chunker["Sentence-aware Chunker"]
  Chunker --> Embedder["Embedding Service"]
  Embedder --> VectorDB["Pinecone in prod / Local vector store in demo"]
  FastAPI --> RAG["RAG Service"]
  RAG --> VectorDB
  RAG --> LLM["OpenAI Chat Model"]
  FastAPI --> Interview["Mock Interview Service"]
```

The app is modular: frontend UI, backend API, AI/RAG services, relational storage, and vector search are separated so each layer can scale independently.

## Folder Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── routes/          # FastAPI endpoint modules
│   │   ├── services/        # PDF, chunking, embeddings, vector DB, RAG, interview
│   │   ├── realtime/        # WebSocket connection manager
│   │   ├── main.py          # App setup and router mounting
│   │   ├── models.py        # SQLAlchemy models
│   │   └── schemas.py       # Pydantic request/response contracts
│   ├── scripts/             # Sample PDF creation and ingestion helpers
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # Layout, cards, progress UI, notifications
│   │   ├── pages/           # Dashboard, chat, admin, resources, progress, interview
│   │   ├── context/         # Auth state
│   │   └── lib/             # API client and types
│   └── package.json
├── sample_data/             # Syllabus, aptitude notes, interview question bank
└── docker-compose.yml       # MySQL for production-like local setup
```

## Implementation Guide

1. Create backend environment:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

2. Create sample PDFs from the included datasets:

```bash
cd backend
python scripts/make_sample_pdfs.py
```

3. Ingest sample PDFs:

```bash
cd backend
python scripts/ingest_samples.py
```

4. Start frontend:

```bash
cd frontend
npm install
npm run dev
```

5. Open `http://localhost:5173`.

Demo accounts are seeded when the backend starts:

- Student: `student@demo.com` / `password123`
- Admin: `admin@demo.com` / `password123`

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/auth/register` | Create student/admin account |
| `POST` | `/api/auth/login` | Return JWT access token |
| `GET` | `/api/auth/me` | Current user profile |
| `POST` | `/api/resources/upload` | Admin PDF upload and vector indexing |
| `GET` | `/api/resources` | List indexed resources |
| `POST` | `/api/search` | Semantic chunk search |
| `POST` | `/api/chat/ask` | Non-streaming RAG answer |
| `POST` | `/api/chat/stream` | Streaming RAG answer with SSE |
| `GET` | `/api/progress/dashboard` | Readiness score and weak topics |
| `PUT` | `/api/progress/topics/{topic}` | Manual progress update |
| `POST` | `/api/interview/start` | Start technical or HR mock interview |
| `POST` | `/api/interview/respond` | Score answer and ask next question |
| `WS` | `/api/notifications/ws` | Realtime upload/indexing updates |

## RAG Pipeline

1. Admin uploads a PDF.
2. PyMuPDF extracts page-wise text.
3. Text is normalized and chunked into about 2,600 characters with 350-character overlap.
4. Each chunk gets a topic label using placement-domain keywords.
5. Embeddings are generated with OpenAI when `OPENAI_API_KEY` is present.
6. Vectors are stored in Pinecone for production, or a local JSON vector store for demo mode.
7. Chat questions are embedded and matched with cosine similarity.
8. If no chunk passes the score threshold, the bot refuses to answer.
9. If context exists, the model receives only retrieved chunks and is instructed to answer only from those chunks.
10. The frontend streams answer tokens and shows sources.

This directly supports the viva point: hallucination is controlled by a retrieval threshold, a strict prompt, and source-grounded responses.

## React Component Structure

- `Layout`: sidebar navigation, profile, realtime notification bell.
- `DashboardPage`: readiness score, progress bars, weak areas, readiness chart.
- `ChatPage`: ChatGPT-style streaming Q&A with source evidence.
- `AdminPage`: upload and ingestion pipeline status.
- `ResourcesPage`: indexed resources and chunk counts.
- `ProgressPage`: topic-wise completion and confidence.
- `InterviewPage`: standout AI mock interviewer for technical and HR practice.

## Deployment

### Backend on Render or Google Cloud

1. Provision MySQL and set `DATABASE_URL=mysql+pymysql://...`.
2. Create a Pinecone index and set `VECTOR_BACKEND=pinecone`, `PINECONE_API_KEY`, and `PINECONE_INDEX_NAME`.
3. Add `OPENAI_API_KEY`, `JWT_SECRET_KEY`, and `FRONTEND_ORIGIN`.
4. Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Frontend on Vercel

1. Import the `frontend/` directory as the Vercel project root.
2. Set `VITE_API_URL=https://your-backend.example.com/api`.
3. Set `VITE_WS_URL=wss://your-backend.example.com/api`.
4. Build command: `npm run build`.
5. Output directory: `dist`.

Vercel CLI alternative:

```bash
cd frontend
vercel
vercel --prod
```

## Viva Explanation

- Authentication: JWT protects all student, admin, chat, progress, and interview endpoints.
- Admin upload: only admins can upload resources, which prevents untrusted student content from silently changing the knowledge base.
- Chunking: overlap preserves context across boundaries and improves retrieval quality.
- Vector search: cosine similarity ranks chunks by semantic relevance.
- Hallucination control: no relevant chunks means refusal; the LLM receives only retrieved content.
- Streaming: `/api/chat/stream` sends token events over Server-Sent Events.
- Realtime: `/api/notifications/ws` pushes upload/indexing updates.
- Progress: user topic records are updated after grounded Q&A and mock interviews.
- Scalability: FastAPI can run multiple workers, MySQL stores durable records, Pinecone handles vector search, and Vercel serves the static frontend globally.

## Bonus Feature Ideas

- Resume analyzer mapped to job descriptions.
- Daily quiz generator from weak topics.
- Professor/admin analytics for class-wide readiness.
- OCR support for scanned handwritten notes.
- Multi-language explanations for regional student groups.
- Job role tracks: service company, product company, data analyst, cloud engineer.

## Production Notes

- Keep `DEMO_MODE=false` in production and rotate `JWT_SECRET_KEY`.
- Use MySQL backups and object storage for uploaded PDFs.
- Add background workers for large PDFs.
- Add rate limits on chat and upload endpoints.
- Store OpenAI and Pinecone keys only in cloud environment variables.

## References

- OpenAI API docs: https://platform.openai.com/docs
- Vercel deployments: https://vercel.com/docs/deployments/overview
- FastAPI docs: https://fastapi.tiangolo.com/
- Pinecone docs: https://docs.pinecone.io/
