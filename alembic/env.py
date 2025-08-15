# alembic/env.py
# ─────────────────────────────────────────────────────────
# 목적:
#  - alembic.ini의 sqlalchemy.url 대신 환경변수로 DB URL을 읽습니다.
#  - 우선순위: DATABASE_URL → MIGRATION_DATABASE_URL
#  - 레포 루트 및 <repo>/app를 sys.path에 추가해 모듈 import 안정화.
#  - target_metadata는 Base.metadata **하나만** 유지합니다.
#
# 사용 팁:
#  - 런타임:  DATABASE_URL=...@pgbouncer:6432/...
#  - 마이그:  MIGRATION_DATABASE_URL=...@db:5432/...
#  - 둘 다 없으면 에러가 납니다.
#  - 일반적으로 **호스트에서 레포 루트 기준**으로 `alembic upgrade head` 실행을 권장합니다.
#    (현재 컨테이너는 /app만 마운트되어 있으므로 컨테이너 내부 실행은 별도 구성 필요)

from __future__ import annotations

import os
import sys
from logging import getLogger
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import Connection

logger = getLogger("alembic.env")

# ── Alembic 기본 설정/로깅 ─────────────────────────────────
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── sys.path 보정: 레포 루트와 <repo>/app 추가 ─────────────
# env.py 위치: <repo>/alembic/env.py
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # <repo>
APP_DIR   = os.path.join(REPO_ROOT, "app")                                # <repo>/app
for p in (REPO_ROOT, APP_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

# ── 모델 메타데이터 로드 (autogenerate 시 필요) ─────────────
#    우선 'db.models.base'를 시도하고, 실패 시 'app.db.models.base'를 시도합니다.
try:
    from db.models.base import Base  # app/db/models/base.py (권장 임포트 경로)
    logger.info("Loaded Base from db.models.base")
except Exception as e1:
    try:
        from app.db.models.base import Base  # 일부 실행 컨텍스트 호환
        logger.info("Loaded Base from app.db.models.base")
    except Exception as e2:
        logger.error("Failed to import Base: %s / %s", e1, e2)
        raise

# ✅ 반드시 하나만 유지 (이중 정의 금지)
target_metadata = Base.metadata

# ── 핵심: 환경변수에서 DB URL 읽기(우선순위 적용) ───────────
def get_database_url() -> str:
    """
    DB 접속 URL을 환경변수에서 읽습니다.
    우선순위:
      1) DATABASE_URL
      2) MIGRATION_DATABASE_URL
    둘 다 없으면 명시적으로 에러를 냅니다.
    """
    url = os.getenv("DATABASE_URL") or os.getenv("MIGRATION_DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DATABASE_URL 환경변수가 없습니다. "
            "docker-compose.yml의 app.environment에 "
            "DATABASE_URL 또는 MIGRATION_DATABASE_URL을 설정하세요."
        )
    return url

def run_migrations_offline() -> None:
    """
    오프라인 모드: 실제 연결 없이 SQL만 생성.
    """
    db_url = get_database_url()
    context.configure(
        url=db_url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,            # 타입 변경 감지
        compare_server_default=True,  # 서버 기본값 변경 감지
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """
    온라인 모드: 실제 DB에 연결해서 마이그레이션 실행.
    Alembic 단계에서는 풀 이점이 크지 않으므로 NullPool 사용.
    """
    db_url = get_database_url()
    connectable = create_engine(
        db_url,
        poolclass=pool.NullPool,
        future=True,
    )
    with connectable.connect() as connection:  # type: Connection
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )
        with context.begin_transaction():
            context.run_migrations()

# ── 실행 분기 ──────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
