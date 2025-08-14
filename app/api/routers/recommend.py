# app/api/routers/recommend.py
# ─────────────────────────────────────────────────────────
# 질의 임베딩 → pgvector HNSW로 Top-K 후보 검색
# - GET /api/v1/recommend/search?q=...&k=10
#
# 전제:
#   - menu_items(embedding_vec vector) 테이블 + HNSW 인덱스 존재
#   - app/services/embeddings.py 에서 SentenceTransformer 로드
#   - app/database.get_db 로 세션 주입
#
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import Any, Dict
from app.database import get_db
from app.services.embeddings import embed_texts

router = APIRouter(prefix="/api/v1/recommend", tags=["recommend"])

@router.get("/search")
def recommend_by_query(
    q: str = Query(..., description="사용자 질의(기분/상황/선호 등)"),
    k: int = Query(10, ge=1, le=50, description="추천 개수"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    # 1) 질의 임베딩 생성
    try:
        query_vec = embed_texts([q])[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"임베딩 생성 실패: {e}")

    # 2) pgvector <-> 유사도 정렬로 Top-K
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

    # 3) 결과 반환
    return {"query": q, "count": len(rows), "items": [dict(r) for r in rows]}
