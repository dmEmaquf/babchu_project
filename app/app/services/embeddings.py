# app/services/embeddings.py
# ─────────────────────────────────────────────────────────
# 목적:
#  - Sentence-Transformers로 768차원 임베딩을 생성합니다.
#  - E5 계열 권장 프리픽스(query:/passage:)와 정규화(normalize) 적용.
#  - 모델은 multilingual-e5-**base** (768차원)로 고정해 DB 스키마와 일치.
# ─────────────────────────────────────────────────────────

from typing import List
from functools import lru_cache
from sentence_transformers import SentenceTransformer

# 768차원 모델(다국어) → DB의 vector(768)과 일치
_MODEL_NAME = "intfloat/multilingual-e5-base"

@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    """모델은 프로세스당 1회 로드 후 캐시합니다."""
    return SentenceTransformer(_MODEL_NAME)

def _to_list2d(arr) -> List[List[float]]:
    """numpy 배열을 파이썬 list[list[float]]로 변환"""
    return [row.tolist() for row in arr]

def embed_passages(texts: List[str]) -> List[List[float]]:
    """
    컨텐츠(메뉴명/태그 등) 임베딩.
    E5 권장: 'passage:' 접두사 적용, 정규화 켬.
    """
    model = _get_model()
    inputs = [f"passage: {t}".strip() for t in texts]
    vecs = model.encode(inputs, normalize_embeddings=True, convert_to_numpy=True)
    return _to_list2d(vecs)

def embed_queries(texts: List[str]) -> List[List[float]]:
    """
    질의 임베딩.
    E5 권장: 'query:' 접두사 적용, 정규화 켬.
    """
    model = _get_model()
    inputs = [f"query: {t}".strip() for t in texts]
    vecs = model.encode(inputs, normalize_embeddings=True, convert_to_numpy=True)
    return _to_list2d(vecs)
