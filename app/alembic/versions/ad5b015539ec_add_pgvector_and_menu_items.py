"""add_pgvector_and_menu_items

Revision ID: ad5b015539ec
Revises: 6b783782cd13
Create Date: 2025-08-09 09:07:16.634576
"""

# ─────────────────────────────────────────────────────────
# 목적:
#   1) pgvector 확장 설치(없으면 생성)
#   2) menu_items 테이블 생성(id, name, tags, created_at)
#   3) embedding_vec vector(768) 컬럼 추가
#   4) HNSW 인덱스 생성(vector_l2_ops 기준)
#
# 비고:
#   - 차원 수(768)는 사용하는 임베딩 모델(e5-small 등)에 맞춰 변경 가능
#   - HNSW 인덱스는 pgvector >= 0.5에서 지원
#   - 확장은 다른 오브젝트가 의존할 수 있어 downgrade에서 제거하지 않음
# ─────────────────────────────────────────────────────────

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Alembic revision identifiers.
revision: str = "ad5b015539ec"
down_revision: Union[str, Sequence[str], None] = "6b783782cd13"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """스키마 업그레이드: 확장/테이블/컬럼/인덱스 생성"""

    # 1) pgvector 확장 설치 (이미 있으면 건너뜀)
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # 2) menu_items 테이블 생성
    op.create_table(
        "menu_items",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String, nullable=False, unique=True),
        sa.Column("tags", sa.String, nullable=True),  # 예: "한식,매운맛,국물"
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("NOW()"),
            nullable=False,
        ),
    )

    # 3) 임베딩 벡터 컬럼 추가 (차원 수는 모델에 맞게 조정)
    op.execute(
        "ALTER TABLE menu_items "
        "ADD COLUMN IF NOT EXISTS embedding_vec vector(768)"
    )

    # 4) HNSW 인덱스 생성 (L2 거리 기준)
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_menu_items_embedding_hnsw
        ON menu_items
        USING hnsw (embedding_vec vector_l2_ops)
        """
    )


def downgrade() -> None:
    """스키마 다운그레이드: 인덱스/테이블만 제거(확장은 유지)"""

    # 인덱스 삭제
    op.drop_index("idx_menu_items_embedding_hnsw", table_name="menu_items")

    # 테이블 삭제
    op.drop_table("menu_items")

    # 주의: vector 확장은 다른 객체가 사용할 수 있으므로 보존합니다.
    # 필요 시 아래 주석을 해제하여 확장을 제거할 수 있습니다.
    # op.execute("DROP EXTENSION IF EXISTS vector")
