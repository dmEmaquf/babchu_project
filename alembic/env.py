# alembic/env.py
# ─────────────────────────────────────────────────────────
# 목적:
#  - alembic.ini의 sqlalchemy.url 대신 "환경변수"로 DB URL을 읽습니다.
#  - 우선순위: DATABASE_URL → MIGRATION_DATABASE_URL
#    (마이그레이션 시 PgBouncer 이슈가 있으면 MIGRATION_DATABASE_URL만으로도 동작)
#  - docker-compose.yml 의 app.environment 에서 값을 주입해 사용합니다.
#
# 사용 팁:
#  - 일반 실행(런타임)은 DATABASE_URL=...@pgbouncer:6432/...
#  - 마이그레이션은 MIGRATION_DATABASE_URL=...@db:5432/...
#  - 둘 다 설정되어 있으면 DATABASE_URL이 우선되지만,
#    DATABASE_URL이 비어있으면 MIGRATION_DATABASE_URL을 자동 사용합니다.
#  - 일회성으로 env 덮어쓰고 싶으면:
#      DATABASE_URL="postgresql+psycopg2://user:pass@db:5432/dbname" alembic upgrade head
#    처럼 명령 앞에 붙여 실행하시면 됩니다.

import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import Connection

# ── Alembic 기본 설정/로깅 로드 ───────────────────────────────
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── 프로젝트 경로 추가 (alembic 폴더가 /app/alembic 인 경우) ──
#    /app 를 sys.path 에 추가해서 app 패키지 import 가능하게 함.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# ── 모델 메타데이터 로드 (autogenerate 시 필요) ───────────────
try:
    # 실제 프로젝트 경로에 맞게 조정하세요.
    from app.database import Base  # declarative_base()
    target_metadata = Base.metadata
except Exception:
    # autogenerate를 안 쓰면 None이어도 됩니다.
    target_metadata = None


# ── 핵심: 환경변수에서 DB URL 읽기(우선순위 적용) ─────────────
def get_database_url() -> str:
    """
    DB 접속 URL을 환경변수에서 읽습니다.
    우선순위:
      1) DATABASE_URL
      2) MIGRATION_DATABASE_URL
    둘 다 없으면 명시적으로 에러를 냅니다.
    """
    url = os.getenv("DATABASE_URL")
    if not url:
        url = os.getenv("MIGRATION_DATABASE_URL")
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
    alembic -x ... 같은 옵션이 없다면 환경변수에서 URL을 읽습니다.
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


# ── 실행 분기 ────────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
