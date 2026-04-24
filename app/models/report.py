from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from datetime import datetime
from app.database import Base

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, index=True)
    reported_id = Column(Integer, index=True)
    reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
