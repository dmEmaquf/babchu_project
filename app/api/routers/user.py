# app/api/routers/user.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db  # <- working_dir=/app 기준

router = APIRouter()

@router.get("/ping", tags=["user"])
def ping() -> dict:
    return {"ok": True, "router": "user", "endpoint": "/user/ping"}

@router.get("/db-ping", tags=["user"])
def db_ping(db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    return {"ok": True, "db": "alive"}
