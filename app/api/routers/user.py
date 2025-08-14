# app/api/routers/user.py
# ─────────────────────────────────────────────────────────
# 사용자 관련 라우터 (표준)
# - GET  /user/ping    : 라우터 등록/동작 확인
# - GET  /user/db-ping : SQLAlchemy 세션으로 DB 핑(연결 확인)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

# 중앙 의존성에서 세션 주입 (※ working_dir=/app → 'from database' 사용)
from database import get_db

router = APIRouter()

@router.get("/ping", tags=["user"])
def ping() -> dict:
    return {"ok": True, "router": "user", "endpoint": "/user/ping"}

@router.get("/db-ping", tags=["user"])
def db_ping(db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    return {"ok": True, "db": "alive"}
