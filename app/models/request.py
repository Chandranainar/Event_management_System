from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class ManagerRequest(Base):
    __tablename__ = "manager_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True) # One request per user at a time
    reason = Column(Text, nullable=False)
    status = Column(String, default="pending") # pending, approved, rejected
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship to fetch User details (Name, Email) easily
    user = relationship("User", back_populates="manager_request")