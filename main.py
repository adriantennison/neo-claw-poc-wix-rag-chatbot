from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Wix RAG Chatbot POC", version="0.1.0")
knowledge_base = []
usage = {}

class SourceIn(BaseModel):
    kind: str = Field(description="pdf|doc|txt|url|website")
    title: str
    content: str
    tags: List[str] = []

class QueryIn(BaseModel):
    session_id: str
    query: str
    plan: str = "free"

@app.post('/sources')
def add_source(source: SourceIn):
    knowledge_base.append({**source.model_dump(), 'id': len(knowledge_base)+1, 'created_at': datetime.utcnow().isoformat()})
    return {"status": "indexed", "source_id": len(knowledge_base), "chunks": max(1, len(source.content)//300)}

@app.get('/sources')
def list_sources():
    return knowledge_base

@app.post('/chat')
def chat(req: QueryIn):
    state = usage.setdefault(req.session_id, {"count": 0, "plan": req.plan})
    state['count'] += 1
    if req.plan == 'free' and state['count'] > 3:
        raise HTTPException(status_code=402, detail={"message": "Free query limit reached", "upgrade_url": "/billing/upgrade", "remaining": 0})

    matches = []
    for item in knowledge_base:
        hay = f"{item['title']}\n{item['content']}\n{' '.join(item.get('tags', []))}".lower()
        score = sum(1 for token in req.query.lower().split() if token in hay)
        if score:
            matches.append((score, item))
    matches.sort(key=lambda x: x[0], reverse=True)
    top = [m[1] for m in matches[:3]]
    answer = "I found relevant material in: " + ", ".join(t['title'] for t in top) if top else "No direct match found yet — add more docs or website content."
    return {
        "answer": answer,
        "citations": [{"title": t['title'], "kind": t['kind']} for t in top],
        "usage": state,
        "admin_preview": {"total_sources": len(knowledge_base), "matched_sources": len(top)}
    }

@app.get('/admin/overview')
def admin_overview():
    return {"total_sources": len(knowledge_base), "sessions": usage, "plans": {sid: data['plan'] for sid, data in usage.items()}}

@app.get('/health')
def health():
    return {"status": "healthy", "time": datetime.utcnow().isoformat()}
