# app/api/routers/recommend.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import Any, Dict
from database import get_db            # <- working_dir=/app 기준
from services.embeddings import embed_texts

router = APIRouter(prefix="/api/v1/recommend", tags=["recommend"])

@router.get("/search")
def recommend_by_query(
    q: str = Query(...), k: int = Query(10, ge=1, le=50), db: Session = Depends(get_db),
) -> Dict[str, Any]:
    try:
        query_vec = embed_texts([q])[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"임베딩 생성 실패: {e}")

    rows = db.execute(
        text("""
            SELECT id, name, tags, created_at
            FROM menu_items
            WHERE embedding_vec IS NOT NULL
            ORDER BY embedding_vec <-> :qvec
            LIMIT :k
        """),
        {"qvec": query_vec, "k": k},
    ).mappings().all()

    return {"query": q, "count": len(rows), "items": [dict(r) for r in rows]}
