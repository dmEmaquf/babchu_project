# app/models/recommend.py
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base

class RecommendResult(Base):
    __tablename__ = "recommend_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    menu_name = Column(String, nullable=False)
    reason = Column(String)  # GPT 응답 요약
    created_at = Column(DateTime(timezone=True), server_default=func.now())
