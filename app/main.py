# app/main.py
# ─────────────────────────────────────────────────────────
# Babchu API 엔트리 포인트
# 실행 예:
#   - (레포 루트 기준)   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
#   - (WORKDIR=app 기준) uvicorn main:app      --host 0.0.0.0 --port 8000 --reload
#
# 주요 엔드포인트:
#   - GET /                 : 루트 확인
#   - GET /health, /healthz : 헬스 체크(health 라우터에 위임)
#   - GET /db-test          : DATABASE_URL(PostgreSQL, 보통 PgBouncer 경유) 실접속 테스트
#
# 라우터 포함 정책:
#   - 표준 경로만 사용: app.api.routers.{health,user,recommend}
#   - recommend 라우터는 파일이 아직 없을 수 있으므로 "있으면 포함, 없으면 경고"로 처리
#
# 참고:
#   - DATABASE_URL: 앱 런타임용(PostgreSQL, PgBouncer 경유 권장)
#   - MIGRATION_DATABASE_URL: 마이그레이션/직접 DB 접속이 필요할 때 사용(옵션)

from __future__ import annotations

import logging
import os
import urllib.parse as up
from typing import Optional

import psycopg2
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# ─────────────────────────────────────────────────────────
# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("babchu")

# ─────────────────────────────────────────────────────────
# FastAPI 앱 생성 및 CORS (배포 시 allow_origins 제한 권장)
app = FastAPI(title="Babchu API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: 운영 전 신뢰 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────
# 환경변수
DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
MIGRATION_DATABASE_URL: Optional[str] = os.getenv("MIGRATION_DATABASE_URL")

if not DATABASE_URL:
    logger.warning("환경변수 DATABASE_URL이 설정되지 않았습니다. /db-test 호출 시 500을 반환합니다.")

# ─────────────────────────────────────────────────────────
# 라우터 포함 (표준 경로만 사용)
# - health, user 는 필수 → 즉시 import 후 include
# - recommend 는 선택 → 있으면 include, 없으면 경고만 남김(앱 기동은 계속)
from app.api.routers.health import router as health_router
from app.api.routers.user import router as user_router

app.include_router(health_router, prefix="", tags=["health"])
app.include_router(user_router, prefix="/user", tags=["user"])

try:
    from app.api.routers.recommend import router as recommend_router  # 선택 라우터
    app.include_router(recommend_router, prefix="/api/v1/recommend", tags=["recommend"])
    logger.info("Router 등록: app.api.routers.recommend (prefix=/api/v1/recommend)")
except Exception as e:
    logger.warning("recommend 라우터를 불러오지 못했습니다(선택 기능). 원인: %s", e)

# ─────────────────────────────────────────────────────────
# 루트 핸들러
@app.get("/", tags=["system"])
def read_root():
    return {"message": "Hello from Babchu server!"}

# (헬스 엔드포인트는 health 라우터가 제공: /health, /healthz, /ready)

# ─────────────────────────────────────────────────────────
# 유틸: DSN 마스킹(비밀번호 숨김)
def _mask_dsn(url: Optional[str]) -> str:
    """표시 목적으로 DB DSN에서 비밀번호만 마스킹합니다."""
    if not url:
        return ""
    try:
        # SQLAlchemy 스타일 접두사도 대응: postgresql+psycopg2:// → postgresql://
        parsed = up.urlparse(url.replace("postgresql+psycopg2://", "postgresql://"))
        netloc = parsed.netloc
        if "@" in netloc and ":" in netloc.split("@")[0]:
            user, rest = netloc.split("@", 1)
            u = user.split(":")[0]
            netloc = f"{u}:****@{rest}"
        masked = parsed._replace(netloc=netloc).geturl()
        # 가독성을 위해 원래 접두사로 복구
        masked = masked.replace("postgresql://", "postgresql+psycopg2://")
        return masked
    except Exception:
        return "postgresql+psycopg2://***:****@***:5432/***"

# ─────────────────────────────────────────────────────────
# DB 연결 테스트 (PgBouncer 경유 권장)
@app.get("/db-test", tags=["system"])
def test_db():
    """
    DATABASE_URL로 실제 접속 테스트.
    - 성공 시 현재 데이터베이스명과 서버 시간을 반환합니다.
    - 실패 시 500 에러와 함께 테스트에 사용된 DSN(마스킹)을 반환합니다.
    """
    if not DATABASE_URL:
        raise HTTPException(status_code=500, detail="DATABASE_URL이 설정되지 않았습니다.")

    # SQLAlchemy 접두사(+psycopg2)를 psycopg2용으로 치환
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
