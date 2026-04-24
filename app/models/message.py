from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from datetime import datetime
from app.database import Base

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, index=True)
    receiver_id = Column(Integer, index=True)
    content = Column(Text, nullable=True)
    photo_url = Column(String, nullable=True)
    is_read = Column(Integer, default=0) # 0 para não lido, 1 para lido
    created_at = Column(DateTime, default=datetime.utcnow)
