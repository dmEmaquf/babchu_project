# app/scripts/seed_menu_items.py
# ─────────────────────────────────────────────────────────
# 목적:
#   - menu_items 테이블에 기본 샘플 데이터를 INSERT 합니다.
# 사용:
#   export DATABASE_URL="postgresql+psycopg2://babchu:비번@db:5432/babchu_db"
#   python app/scripts/seed_menu_items.py
# ─────────────────────────────────────────────────────────

import os
from sqlalchemy import create_engine, text

DB_URL = os.environ.get("DATABASE_URL")
assert DB_URL, "DATABASE_URL 환경변수가 필요합니다."

# 간단한 시드 데이터 (서비스에 맞게 수정/추가 가능)
SEED_ITEMS = [
    {"name": "김치찌개", "tags": "한식,매운맛,국물"},
    {"name": "된장찌개", "tags": "한식,구수함,국물"},
    {"name": "부대찌개", "tags": "한식,매운맛,햄,국물"},
    {"name": "잔치국수", "tags": "한식,담백,면"},
    {"name": "비빔냉면", "tags": "한식,매운맛,차가움,면"},
    {"name": "마라탕", "tags": "중식,매운맛,국물"},
    {"name": "초밥", "tags": "일식,담백,밥"},
    {"name": "우동", "tags": "일식,담백,국물,면"},
    {"name": "쌀국수", "tags": "베트남,담백,국물,면"},
    {"name": "짜장면", "tags": "중식,달달,면"},
]

def main():
    engine = create_engine(DB_URL, future=True)
    with engine.begin() as conn:
        for item in SEED_ITEMS:
            # name UNIQUE 제약: 중복이면 무시
            conn.execute(
                text("""
                    INSERT INTO menu_items (name, tags)
                    VALUES (:name, :tags)
                    ON CONFLICT (name) DO NOTHING
                """),
                item,
            )
    print(f"시드 완료: {len(SEED_ITEMS)}건 시도(중복은 건너뜀).")

if __name__ == "__main__":
    main()
