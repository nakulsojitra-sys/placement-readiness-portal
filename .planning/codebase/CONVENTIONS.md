# Conventions

## General
- **Architecture**: Modular Monolith / Multi-repo style workspace.
- **Documentation**: README-driven with detailed architecture explanations.

## Backend (FastAPI/Python)
- **Typing**: Strict type hinting is used across all modules.
- **REST**: Standard RESTful patterns for endpoints.
- **Database**: SQLAlchemy models with Pydantic schemas for request/response validation.
- **Auth**: JWT-based stateless authentication.
- **Internal Methods**: Prefixed with `_` for module-local utility functions.

## Frontend (React/TypeScript)
- **Component Style**: Modern functional components with hooks.
- **State Management**: React Context for global state (Auth).
- **Navigation**: Lazy-loaded routes via `react-router-dom`.
- **Styling**: Tailwind CSS utility classes.
- **Naming**: PascalCase for components, camelCase for functions/variables.
