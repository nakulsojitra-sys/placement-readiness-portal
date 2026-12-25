# Learning and deployment guide

## Local learning workflows

Sign in and open Study plan & quizzes. Select a topic, answer every question and
check the explanations. The weekly plan prioritizes topics without an assessment,
followed by topics with the lowest latest quiz accuracy. Practice history includes
quiz results and interview sessions. Select Review to inspect an interview transcript.

The admin workspace includes aggregate quiz accuracy for the last 30 days and
resource removal. Upload a replacement after removing an old document.

## Academic content

The original starter notes live in `sample_data/expanded_notes.md`. The question
bank contains 245 questions across eight topics, including 200 generated aptitude
variations. Quizzes sample up to ten questions per topic. Most topics currently
have six questions each. The coding practice library has 100 generated output
exercises across four introductory patterns. These exercises check answers and do
not execute submitted code.
From the backend directory, run `python scripts/ingest_expanded.py` to index
the notes. Existing titles are skipped. Run `python scripts/evaluate_rag.py` to
measure source keyword recall and inspect unsupported queries. The evaluation
includes 14 distinct questions with eight prompt variations each. It does not
measure answer correctness or substitute for a larger independently reviewed
question bank. Review answers and citations separately.

## Cloud configuration

Deploy the backend from the backend directory on Render or Google Cloud using
`pip install -r requirements.txt` and
`uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
Provision managed MySQL and configure DATABASE_URL with a mysql+pymysql URL.
Set DEMO_MODE=false, ENVIRONMENT=production, a unique JWT_SECRET_KEY and
FRONTEND_ORIGIN to the deployed frontend origin. Configure OPENAI_API_KEY and
PINECONE_API_KEY, PINECONE_INDEX_NAME and VECTOR_BACKEND=pinecone. The index
must use cosine similarity and the dimensions of the selected embedding model.
Reindex all resources with the same embedding model before switching environments.
Use persistent storage for uploads and database backups. Provision an initial
administrator through a controlled database process.

Import the frontend directory into Vercel with build command `npm run build`
and output directory `dist`. Set VITE_API_URL to the HTTPS backend URL plus
/api and VITE_WS_URL to the WSS backend URL plus /api. Configure SPA fallback
for client routes. Verify health, sign-in, quiz submission, chat streaming,
interview review and resource upload after deployment.

Cloud deployment requires provisioned accounts, credentials and billing where
applicable. The local demo uses SQLite and a local vector store. Local interview
scores are simple heuristics without an LLM configured. The browser timer is
informational and does not enforce a time limit.
# Vercel demo deployment

The Vite frontend and FastAPI backend can be imported as separate Vercel projects,
with root directories `frontend` and `backend` respectively. Set `VITE_API_URL`
to the backend's HTTPS URL followed by `/api`, and `VITE_WS_URL` to its WSS URL
followed by `/api`. Set `FRONTEND_ORIGIN` on the API to the frontend origin.

The Vercel entrypoint defaults to an ephemeral SQLite database and temporary
files for demonstrations. Data and sessions may reset or differ between function
instances. For a persistent deployment, configure a managed MySQL database,
Pinecone, an OpenAI key and a stable `JWT_SECRET_KEY` through the hosting
provider's environment settings. Configure persistent object storage before
relying on uploaded files. Do not commit environment files or credentials.
