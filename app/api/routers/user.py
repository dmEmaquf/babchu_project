# app/api/routers/user.py
# ─────────────────────────────────────────────────────────
# 사용자 관련 라우터 (표준)
# - GET  /user/ping      : 라우터 등록/동작 확인
# - GET  /user/db-ping   : SQLAlchemy 세션으로 DB 핑(연결 확인)
#
# 의존성:
#   - app.database.get_db : 중앙에서 세션 주입 (세션 수명/정책 일원화)
#
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

# 중앙 의존성에서 세션 주입
from app.database import get_db

router = APIRouter()

@router.get("/ping", tags=["user"])
def ping() -> dict:
    """라우터 정상 동작 확인용 엔드포인트"""
    return {"ok": True, "router": "user", "endpoint": "/user/ping"}

@router.get("/db-ping", tags=["user"])
def db_ping(db: Session = Depends(get_db)) -> dict:
    """
    DB 연결 확인용 엔드포인트.
    - SELECT 1 을 수행해 연결/트랜잭션이 정상인지 확인합니다.
    """
    db.execute(text("SELECT 1"))
    return {"ok": True, "db": "alive"}
