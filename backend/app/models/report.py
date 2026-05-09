from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, JSON
from app.db.base import Base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    summary = Column(JSON, nullable=False)   # {tips:[], gaps:[], badges:[]}
    scores = Column(JSON, nullable=True)     # {tech: x, comms: y, body: z}
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")
