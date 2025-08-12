# app/database.py
# 목적: SQLAlchemy 세션/엔진을 DATABASE_URL 기반으로 생성
# - docker-compose의 app.environment에 주입된 DATABASE_URL을 그대로 사용
# - 예: postgresql+psycopg2://babchu:changeme@pgbouncer:6432/babchu_db

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL 환경변수가 없습니다. "
        "docker-compose.yml의 app.environment에 DATABASE_URL이 설정되어야 합니다."
    )

# 연결 풀은 Alembic이 아닌 앱 런타임에서만 의미가 있으므로 기본값으로 둡니다.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,   # 죽은 커넥션 자동 감지
    future=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()

def get_db():
    """FastAPI 의존성용 세션 제공자"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
