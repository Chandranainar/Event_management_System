from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse
from app.api.v1.dependencies import get_current_user # Our security guard

router = APIRouter()

# 1. GET ALL EVENTS (For the Home Page)
# Anyone can see events (no login required? Or only logged in? Let's assume public for now)
@router.get("/", response_model=List[EventResponse])
async def read_events(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Event).offset(skip).limit(limit))
    events = result.scalars().all()
    return events

# 2. CREATE EVENT (For the Admin/Organizer)
@router.post("/", response_model=EventResponse)
async def create_event(
    event: EventCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):  
    if current_user.role not in [Role.EVENT_MANAGER, Role.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be an Event Manager to create events."
        )
    new_event = Event(
        **event.model_dump(),
        organizer_id=current_user.id  # Auto-assign the logged-in user
    )
    db.add(new_event)
    await db.commit()
    await db.refresh(new_event)
    return new_event