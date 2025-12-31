from sqlalchemy import Integer, String, ForeignKey, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from datetime import datetime

class ManagerRequest(Base):
    __tablename__ = "manager_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    
    organization_name: Mapped[str] = mapped_column(String(150), nullable=False)
    organization_id: Mapped[str] = mapped_column(String(50), nullable=False)
    id_proof_path: Mapped[str] = mapped_column(String(255), nullable=False)

    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")

    # --- ADD THIS COLUMN ---
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="manager_request")