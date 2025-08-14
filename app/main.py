# app/main.py
# ─────────────────────────────────────────────────────────
# Babchu API 엔트리 포인트
# - working_dir=/app, uvicorn main:app 에 맞춘 모듈 경로 사용

from __future__ import annotations

import logging
import os
import urllib.parse as up
from typing import Optional

import psycopg2
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("babchu")

app = FastAPI(title="Babchu API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: 운영 전 신뢰 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
MIGRATION_DATABASE_URL: Optional[str] = os.getenv("MIGRATION_DATABASE_URL")
if not DATABASE_URL:
    logger.warning("환경변수 DATABASE_URL이 설정되지 않았습니다. /db-test 호출 시 500을 반환합니다.")

# ─────────────────────────────────────────────────────────
# 라우터 포함 (※ working_dir=/app → 'from api.routers...' 경로 사용)
from api.routers.health import router as health_router
from api.routers.user import router as user_router

app.include_router(health_router, prefix="", tags=["health"])
app.include_router(user_router, prefix="/user", tags=["user"])

# 선택 라우터(recommend): 파일이 없으면 앱은 계속 동작
try:
    from api.routers.recommend import router as recommend_router
    app.include_router(recommend_router, prefix="/api/v1/recommend", tags=["recommend"])
    logger.info("Router 등록: api.routers.recommend (prefix=/api/v1/recommend)")
except Exception as e:
    logger.warning("recommend 라우터를 불러오지 못했습니다(선택 기능). 원인: %s", e)

# ─────────────────────────────────────────────────────────
@app.get("/", tags=["system"])
def read_root():
    return {"message": "Hello from Babchu server!"}

def _mask_dsn(url: Optional[str]) -> str:
    """표시용 DSN 마스킹(비밀번호 숨김)."""
    if not url:
        return ""
    try:
        parsed = up.urlparse(url.replace("postgresql+psycopg2://", "postgresql://"))
        netloc = parsed.netloc
        if "@" in netloc and ":" in netloc.split("@")[0]:
            user, rest = netloc.split("@", 1)
            u = user.split(":")[0]
            netloc = f"{u}:****@{rest}"
        masked = parsed._replace(netloc=netloc).geturl()
        return masked.replace("postgresql://", "postgresql+psycopg2://")
    except Exception:
        return "postgresql+psycopg2://***:****@***:5432/***"

@app.get("/db-test", tags=["system"])
def test_db():
    """DATABASE_URL로 실제 접속 테스트."""
    if not DATABASE_URL:
        raise HTTPException(status_code=500, detail="DATABASE_URL이 설정되지 않았습니다.")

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
