# app/api/routers/user.py
# ─────────────────────────────────────────────────────────
# 사용자 관련 라우터 (표준)
# - GET  /user/ping    : 라우터 등록/동작 확인
# - GET  /user/db-ping : SQLAlchemy 세션으로 DB 핑(연결 확인)

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db  # working_dir=/app 기준

router = APIRouter()

@router.get("/ping", tags=["user"])
def ping() -> dict:
    """라우터 정상 동작 확인용"""
    return {"ok": True, "router": "user", "endpoint": "/user/ping"}

@router.get("/db-ping", tags=["user"])
def db_ping(db: Session = Depends(get_db)) -> dict:
    """단순 SELECT 1로 커넥션 확인"""
    db.execute(text("SELECT 1"))
    return {"ok": True, "db": "alive"}
