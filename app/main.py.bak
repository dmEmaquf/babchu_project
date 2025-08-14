# app/main.py
# ─────────────────────────────────────────────────────────
# FastAPI 엔트리 포인트. uvicorn main:app --host 0.0.0.0 --port 8000
# - 런타임: DATABASE_URL (PgBouncer 경유)
# - 마이그: MIGRATION_DATABASE_URL (DB 직결)
# - /db-test : DATABASE_URL로 연결 체크 (+ 어떤 DSN으로 테스트했는지 반환)

from fastapi import FastAPI, HTTPException
import os
import psycopg2
import urllib.parse as up
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("babchu")

app = FastAPI(title="Babchu API")

# 라우터가 아직 없으면 경고만 출력
try:
    from routers.user_router import router as user_router
    app.include_router(user_router, prefix="/user", tags=["user"])
except Exception as e:
    logger.warning("user_router 등록 건너뜀: %s", e)

DATABASE_URL = os.getenv("DATABASE_URL")
MIGRATION_DATABASE_URL = os.getenv("MIGRATION_DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL 환경변수가 없습니다.")

def _mask_dsn(url: str) -> str:
    if not url:
        return url
    # 비밀번호 마스킹
    try:
        parsed = up.urlparse(url.replace("postgresql+psycopg2://", "postgresql://"))
        netloc = parsed.netloc
        if "@" in netloc and ":" in netloc.split("@")[0]:
            user, rest = netloc.split("@", 1)
            u = user.split(":")[0]
            netloc = f"{u}:****@{rest}"
        masked = parsed._replace(netloc=netloc).geturl()
        # 표시만 postgresql+psycopg2로 되돌림(가독성)
        masked = masked.replace("postgresql://", "postgresql+psycopg2://")
        return masked
    except Exception:
        return "****"

@app.get("/")
def read_root():
    return {"message": "Hello from Babchu server!"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/db-test")
def test_db():
    """
    DATABASE_URL로 실제 접속 테스트.
    (참고) 마이그 테스트가 필요하면 MIGRATION_DATABASE_URL로도 시도해볼 수 있음.
    """
    url = DATABASE_URL.replace("postgresql+psycopg2://", "postgresql://")
    up.uses_netloc.append("postgresql")
    parsed = up.urlparse(url)

    dbname = parsed.path.lstrip("/")
    user = parsed.username
    password = parsed.password
    host = parsed.hostname
    port = parsed.port

    try:
        conn = psycopg2.connect(
            dbname=dbname, user=user, password=password, host=host, port=port
        )
        with conn.cursor() as cur:
            cur.execute("select current_database(), now()")
            row = cur.fetchone()
        conn.close()
        return {
            "message": "Database connection successful!",
            "tested_url": _mask_dsn(DATABASE_URL),
            "current_database": row[0],
            "server_time": str(row[1]),
        }
    except Exception as e:
        logger.exception("DB 연결 실패")
        raise HTTPException(
            status_code=500,
            detail=f"DB connection failed: {e}\n(tested_url={_mask_dsn(DATABASE_URL)})",
        )
