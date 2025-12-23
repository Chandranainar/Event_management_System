from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String, nullable=False)
    event_type = Column(String, default="offline") # "online" or "offline"
    capacity = Column(Integer, default=100)
    
    # Relationships
    organizer_id = Column(Integer, ForeignKey("users.id"))
    organizer = relationship("User", back_populates="events")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    date = Column(DateTime(timezone=True), nullable=False)