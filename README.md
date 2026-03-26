# Wix RAG Chatbot POC

A compact FastAPI proof of concept for a **Wix-embedded RAG chatbot** with:
- document/URL indexing
- retrieval-backed answers with citations
- a simple usage paywall
- an admin overview endpoint

## Run
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Demo flow
1. POST `/sources` with PDF/doc/txt/url content.
2. POST `/chat` with `session_id`, `query`, and `plan`.
3. Free users hit the paywall after 3 queries.
4. GET `/admin/overview` to inspect usage and indexed sources.

## What this demonstrates
- the content-ingestion shape needed for custom PDFs/docs/URLs
- retrieval and citation plumbing
- monetisation guardrails
- an admin surface that could sit behind a Wix dashboard
