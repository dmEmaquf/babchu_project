# app/api/routers/user.py
# ─────────────────────────────────────────────────────────
# 사용자 관련 라우터 예시
# - /user/ping : 라우터 등록/동작 확인용

from fastapi import APIRouter

router = APIRouter()

@router.get("/ping", tags=["user"])
def ping():
    """라우터 정상 동작 확인용 엔드포인트"""
    return {"ok": True, "router": "user", "endpoint": "/user/ping"}
