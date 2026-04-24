from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean, String
from datetime import datetime
from app.database import Base

class Like(Base):
    __tablename__ = "likes"

    id = Column(Integer, primary_key=True, index=True)
    liker_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    liked_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_pass = Column(Boolean, default=False)        # True = passou (X)
    is_super_like = Column(Boolean, default=False)  # True = super like ⭐
    # action_type: 'like' | 'pass' | 'super_like' | 'block' | 'hide'
    action_type = Column(String, default='like')
    created_at = Column(DateTime, default=datetime.utcnow)
