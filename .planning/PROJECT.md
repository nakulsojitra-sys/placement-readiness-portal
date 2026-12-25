# Placement Readiness Portal - Next Gen

## What This Is
A major upgrade to the existing Placement Readiness Portal to make it universally appealing ("attractive") and highly versatile ("useful for everyone"). We are evolving it from a standard engineering student portal into a premium, universally accessible career preparation platform with a stunning modern UI and expanded feature set.

## Core Value
To provide an engaging, beautiful, and comprehensive AI-driven interview and placement preparation experience that users actively want to use, rather than feel forced to use.

## Context
The project already has a solid backend (FastAPI, Pinecone, OpenAI RAG) and a functional frontend (React, Tailwind). However, the UI needs a massive aesthetic upgrade to meet modern premium standards (glassmorphism, micro-animations, curated palettes). Additionally, the feature set needs to expand beyond basic technical Q&A to include resume analysis, behavioral interview prep, daily quizzes, and support for non-engineering domains to make it "useful for everyone."

## Requirements

### Validated
- ✓ RAG-based Q&A using ingested PDFs.
- ✓ Basic mock interview flow.
- ✓ Student progress tracking.
- ✓ Admin PDF ingestion pipeline.

### Active
- [ ] **UI/UX Overhaul**: Implement a premium, dynamic, and visually stunning design system (vibrant colors, smooth transitions, modern typography).
- [ ] **Resume Analyzer**: Allow users to upload their resume and get AI feedback mapped to job descriptions.
- [ ] **Domain Expansion**: Add support and datasets for non-engineering roles (e.g., Marketing, Finance, HR).
- [ ] **Daily Quizzes**: Gamify the experience with daily quizzes generated from weak topics.
- [ ] **Mobile Responsiveness**: Ensure the beautiful UI works perfectly on mobile devices.

### Out of Scope
- [ ] Native mobile apps (focusing on responsive web first to maximize reach quickly).

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| UI Framework | Sticking with React + Tailwind, but adding Framer Motion or custom CSS animations for the "wow" factor. | — Pending |
| Expanded Audience | Broadening the scope to all job seekers, not just engineering students. | — Pending |

---
*Last updated: 2026-05-08 after initialization*
