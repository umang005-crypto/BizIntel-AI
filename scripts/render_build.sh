#!/usr/bin/env bash

set -euo pipefail

echo "Installing backend dependencies..."
python -m pip install --upgrade pip
python -m pip install -r requirements-backend.txt

echo "Checking dependencies..."
python -m pip check

echo "Building RAG vector index..."
python -m rag.build_index

echo "Verifying RAG retrieval..."
python - <<'PY'
from rag.retriever import get_rag_context

context = get_rag_context(
    "Show completed order revenue by category"
)

if not context.strip():
    raise RuntimeError("RAG retrieval verification failed")

print("PASS: RAG retrieval verified")
PY

echo "Backend build completed successfully."
