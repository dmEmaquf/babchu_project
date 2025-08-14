# app/api/routers/health.py
# ─────────────────────────────────────────────────────────
# 헬스/레디니스 엔드포인트 전용 라우터
# - GET /healthz : 모니터링/로드밸런서 확인용 (200 OK 기대)
# - GET /health  : 간단 핑
# - GET /ready   : 의존성 확인(필요 시 DB/Redis 핑 추가 가능)

from fastapi import APIRouter
from typing import Dict, Union

# FastAPI 라우터 인스턴스 생성
router = APIRouter()

@router.get("/healthz", tags=["health"])
def healthz() -> Dict[str, Union[bool, str]]:
    """프로세스/앱 레벨 OK 확인용"""
    return {"ok": True, "service": "babchu-api"}

@router.get("/health", tags=["health"])
def health() -> Dict[str, bool]:
    """간단 핑"""
    return {"ok": True}

@router.get("/ready", tags=["health"])
def ready() -> Dict[str, Union[bool, str]]:
    """레디니스 체크 (필요 시 DB/Redis ping 로직 추가)"""
    # TODO: DB/Redis ping을 붙여 실제 의존성 확인 강화
    return {"ok": True, "deps": "not-checked"}
