# Structure

## Backend (`/backend`)
- `app/`: Main application logic.
    - `routes/`: FastAPI routers for different features (auth, chat, interview, etc.).
    - `services/`: Core business logic and AI orchestration.
    - `models.py`: SQLAlchemy database models.
    - `schemas.py`: Pydantic models for data validation.
    - `database.py`: Database connection and session management.
    - `main.py`: Entry point and application setup.
- `scripts/`: Utility scripts for data ingestion and sample generation.
- `storage/`: Local storage for PDFs and vector data.

## Frontend (`/frontend`)
- `src/`: React source code.
    - `components/`: Reusable UI components (Layout, Cards, UI elements).
    - `pages/`: Page-level components (Dashboard, Chat, Interview, etc.).
    - `context/`: React Context for state management (Auth).
    - `lib/`: API clients, utility functions, and type definitions.
    - `App.tsx`: Main application router and layout wrapper.
- `index.html`: Entry point.
- `vite.config.ts`: Build and dev server configuration.

## Root
- `docker-compose.yml`: Local infrastructure setup (MySQL).
- `README.md`: Project overview and setup instructions.
