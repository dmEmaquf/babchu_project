# app/scripts/test_vector_search.py
# ─────────────────────────────────────────────────────────
# 목적:
#  - 임의 질의로 Top-K 벡터 검색을 수행해 콘솔에 출력합니다.
#  - :qvec 파라미터를 vector(768)로 캐스팅해 <-> 연산을 사용합니다.
# ─────────────────────────────────────────────────────────

import os
import argparse
from sqlalchemy import create_engine, text
from app.services.embeddings import embed_queries

DIM = 768  # DB 스키마와 동일

def _to_vector_literal(vec):
    """pgvector 텍스트 리터럴로 변환: [0.1,0.2,...]"""
    return "[" + ",".join(f"{x:.8f}" for x in vec) + "]"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--q", required=True, help="검색 질의")
    parser.add_argument("--k", type=int, default=5, help="Top-K 개수(기본 5)")
    args = parser.parse_args()

    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL 환경변수가 필요합니다.")

    qvec = embed_queries([args.q])[0]
    if len(qvec) != DIM:
        raise ValueError(f"임베딩 차원 {len(qvec)} != {DIM}")

    qvec_str = _to_vector_literal(qvec)

    engine = create_engine(db_url, future=True)
    with engine.begin() as conn:
        rows = conn.execute(
            text(f"""
                SELECT id, name, tags, created_at
                FROM menu_items
                WHERE embedding_vec IS NOT NULL
                ORDER BY embedding_vec <-> CAST(:qvec AS vector({DIM}))
                LIMIT :k
            """),
            {"qvec": qvec_str, "k": args.k}
        ).mappings().all()

    print(f"query='{args.q}'  count={len(rows)}")
    for r in rows:
        print(f"- #{r['id']}  {r['name']}  ({r.get('tags') or ''})  @ {r['created_at']}")

if __name__ == "__main__":
    main()
