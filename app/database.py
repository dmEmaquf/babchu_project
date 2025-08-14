# app/database.py
# ─────────────────────────────────────────────────────────
# 목적: SQLAlchemy 엔진/세션을 DATABASE_URL 기반으로 생성
# - docker-compose의 app.environment에 주입된 DATABASE_URL을 그대로 사용
#   예) postgresql+psycopg2://babchu:changeme@pgbouncer:6432/babchu_db
# - Base 는 "db.models.base"의 declarative_base 를 사용(중복 선언 방지)
# - FastAPI 의존성(get_db) 제공

from __future__ import annotations

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# ⚠️ 모델 메타데이터는 여기서 새로 만들지 않고, 통일된 위치에서 import 합니다.
#    -> Alembic/autogenerate, ORM 모두 같은 Base 를 보도록 강제
from db.models.base import Base  # app/db/models/base.py 의 declarative_base()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # 운영에선 fail-fast 가 유리합니다. (원하시면 경고만 주고 동작하도록 완화 가능)
    raise RuntimeError(
        "DATABASE_URL 환경변수가 없습니다. "
        "docker-compose.yml의 app.environment에 DATABASE_URL을 설정하세요."
    )

# 동기 드라이버(psycopg2) 엔진
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,   # 죽은 커넥션 자동 감지
    pool_recycle=1800,    # 오래된 커넥션 재생성(초) - 환경에 맞춰 조정 가능
    future=True,
)

# 세션 팩토리
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

def get_db() -> Generator[Session, None, None]:
    """FastAPI 의존성용 세션 제공자 (요청 당 1개 세션)"""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
