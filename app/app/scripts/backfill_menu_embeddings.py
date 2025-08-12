# app/scripts/backfill_menu_embeddings.py
# ─────────────────────────────────────────────────────────
# 목적:
#  - menu_items에서 embedding_vec이 비어있는 레코드에 임베딩을 채웁니다.
#  - 파라미터를 vector(768)로 명시 캐스팅하여 DB에 저장합니다.
# ─────────────────────────────────────────────────────────

import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from app.services.embeddings import embed_passages

DIM = 768  # DB 컬럼(vector(768))과 동일해야 함

def _to_vector_literal(vec):
    """pgvector 텍스트 리터럴로 변환: [0.1,0.2,...]"""
    return "[" + ",".join(f"{x:.8f}" for x in vec) + "]"

def main():
    load_dotenv()
    db_url = os.environ.get("DATABASE_URL")
    assert db_url, "DATABASE_URL 환경변수가 필요합니다."

    engine = create_engine(db_url, future=True)

    with engine.begin() as conn:
        rows = conn.execute(text("""
            SELECT id, name, COALESCE(tags, '') AS tags
            FROM menu_items
            WHERE embedding_vec IS NULL
            ORDER BY id
            LIMIT 1000
        """)).mappings().all()

        if not rows:
            print("백필할 레코드가 없습니다.")
            return

        texts = [f"{r['name']} / {r['tags']}".strip(" /") for r in rows]
        vectors = embed_passages(texts)

        # 차원 검증(안전장치)
        for v in vectors:
            if len(v) != DIM:
                raise ValueError(f"임베딩 차원 {len(v)} != {DIM}")

        for row, vec in zip(rows, vectors):
            vec_str = _to_vector_literal(vec)  # 벡터 리터럴로 전송
            conn.execute(
                text(f"""
                    UPDATE menu_items
                    SET embedding_vec = CAST(:vec AS vector({DIM}))
                    WHERE id = :id
                """),
                {"vec": vec_str, "id": row["id"]}
            )

    print(f"백필 완료: {len(rows)}건")

if __name__ == "__main__":
    main()
