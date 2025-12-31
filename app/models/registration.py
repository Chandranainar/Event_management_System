from sqlalchemy import Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.core.database import Base
from datetime import datetime
class Registration(Base):
    __tablename__ = "registrations"

    # 1. We use Integer here to match your User/Event IDs
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # 2. Foreign Keys MUST be Integers
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    event_id: Mapped[int] = mapped_column(Integer, ForeignKey("events.id"))
    
    # 3. Extras
    status: Mapped[str] = mapped_column(String, default="pending") # I added this because your logs showed it was missing/expected
    registered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # 4. Relationships
    user = relationship("User", back_populates="registrations")
    event = relationship("Event", back_populates="registrations")