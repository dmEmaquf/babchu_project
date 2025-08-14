# alembic/env.py
# ─────────────────────────────────────────────────────────
# 목적:
#  - alembic.ini의 sqlalchemy.url 대신 "환경변수"로 DB URL을 읽습니다.
#  - 우선순위: DATABASE_URL → MIGRATION_DATABASE_URL
#    (마이그 시 PgBouncer 이슈가 있으면 MIGRATION_DATABASE_URL만으로도 동작)
#  - 레포 루트 및 /app 경로를 sys.path에 추가해 모듈 import 안정화
#
# 사용 팁:
#  - 런타임: DATABASE_URL=...@pgbouncer:6432/...
#  - 마이그 : MIGRATION_DATABASE_URL=...@db:5432/...
#  - 둘 다 없으면 에러.
#  - 컨테이너 내부에서 alembic을 실행하려면, 이미지/볼륨에 alembic 폴더가 있어야 합니다.

from __future__ import annotations

import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import Connection

# ── Alembic 기본 설정/로깅 ─────────────────────────────────
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── sys.path 보정: 레포 루트와 /app 추가 ───────────────────
# env.py 위치: <repo>/alembic/env.py
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # <repo>
APP_DIR   = os.path.join(REPO_ROOT, "app")                                # <repo>/app

for p in (REPO_ROOT, APP_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

# ── 모델 메타데이터 로드 (autogenerate 시 필요) ─────────────
try:
    # 통일된 Base 사용(중복 선언 금지)
    from db.models.base import Base  # app/db/models/base.py
    target_metadata = Base.metadata
except Exception:
    # autogenerate를 쓰지 않으면 None도 무방
    target_metadata = None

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
    풀은 Alembic 단계에선 불필요하므로 NullPool 사용.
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
