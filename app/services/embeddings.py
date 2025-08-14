# app/services/embeddings.py
# ─────────────────────────────────────────────────────────
# 목적:
#  - Sentence-Transformers로 768차원 임베딩을 생성합니다.
#  - E5 계열 권장 프리픽스(query:/passage:)와 정규화(normalize) 적용.
#  - 모델은 multilingual-e5-BASE (768차원)로 고정 → DB 스키마(vector(768))와 일치.
#
# 제공 함수:
#  - embed_passages(texts): "passage: " 접두사
#  - embed_queries(texts) : "query:   " 접두사
#  - embed_texts(texts, as_passage=False): 호환용 래퍼(기본 query 모드)
#    * 기존 코드에서 import embed_texts 사용 시 경고 제거용

from __future__ import annotations

from functools import lru_cache
from typing import List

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

# ── 호환용 래퍼(기본: query 모드) ────────────────────────────
def embed_texts(texts: List[str], as_passage: bool = False) -> List[List[float]]:
    """
    기존 코드 호환을 위한 래퍼:
    - as_passage=False (기본): embed_queries 사용
    - as_passage=True       : embed_passages 사용
    """
    return embed_passages(texts) if as_passage else embed_queries(texts)
