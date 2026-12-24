# BizIntel AI System Requirements

BizIntel AI is a human-governed business intelligence copilot
that converts natural language business questions into
validated MySQL queries.

## System Workflow

1. The analyst submits a natural language business question.
2. The backend checks business relevance and unsafe intent.
3. The system retrieves authoritative schema and business context.
4. With analyst consent, relevant verified historical feedback
   may be retrieved.
5. Gemini generates a proposed MySQL query.
6. The deterministic SQL validator checks the proposal.
7. The proposed SQL is displayed for human review.
8. The analyst may edit, approve or reject the proposal.
9. Edited SQL must be validated again.
10. Only the exact approved SQL revision may be executed.
11. Execution uses a restricted read-only MySQL account.
12. Results and deterministic analytics are stored.
13. Visualizations and optional AI insights may be generated.
14. The analyst may separately verify business correctness.
15. Verified examples may be embedded with explicit consent.
16. Relevant verified examples may support future SQL generation.

## Main Modules

- Streamlit frontend
- FastAPI backend
- Agent controller
- Live MySQL schema reader
- Static FAISS knowledge base
- Gemini SQL generator
- Deterministic SQL validator
- Human approval and revision management
- Read-only MySQL execution layer
- Business analytics engine
- Visualization engine
- AI insight generator
- Persistent analysis history
- Verified analyst feedback store
- User-specific semantic feedback retrieval
- SQL accuracy benchmarking

## RAG Purpose

RAG provides schema context, business definitions,
relationships and relevant historical analytical examples.

Its intended benefits include improved grounding,
business understanding and SQL generation accuracy.

These benefits must be evaluated empirically.

## Human Governance

- SQL validation is not equivalent to human approval.
- Human approval is not equivalent to business verification.
- No generated SQL may execute automatically.
- Historical feedback is not an executable instruction.
- Feedback retrieval must remain isolated by owner.
- External processing requires the applicable consent.
- Safety and authoritative business definitions take precedence.
