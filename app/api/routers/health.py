# app/api/routers/health.py
from fastapi import APIRouter
from typing import Dict, Union

router = APIRouter()

@router.get("/healthz", tags=["health"])
def healthz() -> Dict[str, Union[bool, str]]:
    return {"ok": True, "service": "babchu-api"}

@router.get("/health", tags=["health"])
def health() -> Dict[str, bool]:
    return {"ok": True}

@router.get("/ready", tags=["health"])
def ready() -> Dict[str, Union[bool, str]]:
    return {"ok": True, "deps": "not-checked"}
