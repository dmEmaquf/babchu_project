# app/api/routers/user.py
# ─────────────────────────────────────────────────────────
# 사용자 관련 라우터 (표준)
# - GET  /user/ping    : 라우터 등록/동작 확인
# - GET  /user/db-ping : SQLAlchemy 세션으로 DB 핑(연결 확인)
#
# 디버그:
# - db-ping에서 예외가 나면 500과 함께 예외 타입/메시지를 JSON으로 반환해
#   원인을 빠르게 파악할 수 있게 합니다. (임시 디버그 로직)
#   문제가 해결되면 try/except 블록을 간결하게 줄여도 됩니다.

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db  # working_dir=/app 기준

router = APIRouter()

@router.get("/ping", tags=["user"])
def ping() -> dict:
    """라우터 정상 동작 확인용"""
    return {"ok": True, "router": "user", "endpoint": "/user/ping"}

@router.get("/db-ping", tags=["user"])
def db_ping(db: Session = Depends(get_db)):
    """
    단순 SELECT 1로 커넥션 확인 + 예외 디버깅.
    - 정상: {"ok": True, "db": "alive", "result": 1}
    - 오류: {"ok": False, "type": "...", "detail": "..."} (HTTP 500)
    """
    try:
        # SQLAlchemy 2.0 스타일: text(...)로 감싸 안전하게 실행
        result = db.execute(text("SELECT 1")).scalar()
        return {"ok": True, "db": "alive", "result": result}
    except Exception as e:
        # 예외 타입/메시지를 그대로 반환하여 원인 파악을 빠르게
        return JSONResponse(
            status_code=500,
            content={"ok": False, "type": e.__class__.__name__, "detail": str(e)},
        )
