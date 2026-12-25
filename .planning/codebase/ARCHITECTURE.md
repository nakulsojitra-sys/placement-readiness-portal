# Architecture

The Placement Readiness Portal follows a decoupled client-server architecture with specialized AI services.

## Overview
- **Frontend**: A Single Page Application (SPA) built with React and TypeScript, communicating with the backend via REST APIs and WebSockets.
- **Backend**: A FastAPI-based REST API that handles authentication, business logic, and orchestrates the AI pipeline.
- **AI Pipeline**: 
    1. **Ingestion**: PDFs are parsed, chunked, and embedded.
    2. **Retrieval**: User queries are embedded and matched against the vector store (RAG).
    3. **Generation**: Retrieved context is passed to the LLM to generate grounded answers.
- **Data Layer**: Dual-database approach using MySQL for relational data and Pinecone/Local-Store for vector data.

## Key Services
- **RAG Service**: Manages the retrieval-augmented generation flow.
- **Interview Service**: Handles the stateful mock interview logic.
- **Vector Store Service**: Abstracts the interaction between Pinecone and local storage.
- **Progress Service**: Tracks and calculates student readiness scores based on interactions.
