# app/models/feedback.py
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    recommend_id = Column(Integer, ForeignKey("recommend_results.id", ondelete="CASCADE"))
    mood = Column(String, nullable=False)         # 예: '행복', '우울', '스트레스'
    satisfaction = Column(Integer, nullable=False)  # 예: 1~5 점수
    created_at = Column(DateTime(timezone=True), server_default=func.now())
