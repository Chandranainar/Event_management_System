from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.models.registration import Registration
from app.core.database import get_db
from app.api.v1.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.event import Event
from app.schemas.event import EventCreate, EventResponse
from app.schemas.registration import RegistrationResponse, RegistrationRead
from typing import List
from app.schemas.event import EventCreate, EventUpdate, EventResponse


router = APIRouter()

# --- 1. NEW VISUALIZATION ENDPOINTS (To fix the blank Home/Dashboard) ---

@router.get("/", response_model=List[EventResponse])
async def get_all_events(
    skip: int = 0, 
    limit: int = 20, 
    db: AsyncSession = Depends(get_db)
):
    """Visualize all events on the Home Page."""
    result = await db.execute(select(Event).offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/my-hosted-events", response_model=List[EventResponse])
async def get_my_hosted_events(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Visualize events created by the logged-in Manager."""
    result = await db.execute(
        select(Event).where(Event.organizer_id == current_user.id)
    )
    return result.scalars().all()

from sqlalchemy.orm import joinedload

@router.get("/my-tickets", response_model=List[RegistrationRead]) # Changed this line
async def get_my_tickets(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Visualize booked tickets with nested Event details."""
    result = await db.execute(
        select(Registration)
        .options(joinedload(Registration.event)) 
        .where(Registration.user_id == current_user.id)
    )
    
    # .unique() is mandatory when using joinedload with AsyncSession
    return result.scalars().unique().all()
# --- 2. YOUR EXISTING LOGIC (Create & Register) ---

@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_in: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.EVENT_MANAGER and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only Managers can create events.")

    new_event = Event(
        title=event_in.title,
        description=event_in.description,
        date=event_in.date,
        location=event_in.location,
        capacity=event_in.capacity,
        event_type=event_in.event_type,
        organizer_id=current_user.id 
    )
    db.add(new_event)
    await db.commit()
    await db.refresh(new_event)
    return new_event

@router.post("/{event_id}/register", response_model=RegistrationResponse)
async def register_for_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    query = select(Registration).where(
        Registration.user_id == current_user.id,
        Registration.event_id == event_id
    )
    existing_registration = await db.scalar(query)
    if existing_registration:
        raise HTTPException(status_code=400, detail="Already registered")

    count_query = select(func.count()).select_from(Registration).where(Registration.event_id == event_id)
    current_count = await db.scalar(count_query)
    if current_count >= event.capacity:
        raise HTTPException(status_code=400, detail="Event full")

    new_registration = Registration(user_id=current_user.id, event_id=event_id)
    db.add(new_registration)
    await db.commit()
    await db.refresh(new_registration)
    return new_registration

# --- 3. YOUR EXISTING LOGIC (Manage Attendees) ---
# app/api/v1/events.py

@router.get("/{event_id}", response_model=EventResponse)
async def get_single_event(
    event_id: int, 
    db: AsyncSession = Depends(get_db)
):
    """Fetch details for one specific event by ID."""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Event not found"
        )
    return event
@router.get("/{event_id}/registrations")
async def get_event_registrations(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event or (event.organizer_id != current_user.id and current_user.role != UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Not authorized")

    query = select(Registration).options(selectinload(Registration.user)).where(Registration.event_id == event_id)
    result = await db.execute(query)
    return result.scalars().all()

@router.put("/{event_id}/registrations/{reg_id}/{action}")
async def update_registration_status(
    event_id: int,
    reg_id: int,
    action: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if action not in ["confirm", "reject"]:
        raise HTTPException(status_code=400, detail="Invalid action")

    event_result = await db.execute(select(Event).where(Event.id == event_id))
    event = event_result.scalar_one_or_none()
    if not event or (event.organizer_id != current_user.id and current_user.role != UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Not authorized")

    reg_result = await db.execute(select(Registration).where(Registration.id == reg_id))
    registration = reg_result.scalar_one_or_none()
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")

    registration.status = "confirmed" if action == "confirm" else "rejected"
    await db.commit()
    return {"message": f"User registration {registration.status}"}

# -------------------------------------------------
# RESPONSE SCHEMA (Response body)
@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: int,
    event_in: EventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Allow only the event organizer to update
    if event.organizer_id != current_user.id or current_user.role != UserRole.EVENT_MANAGER:
        raise HTTPException(status_code=403, detail="Not authorized: Only the Event Manager can update this event")

    # Update fields dynamically
    for key, value in event_in.dict(exclude_unset=True).items():
        setattr(event, key, value)

    await db.commit()
    await db.refresh(event)
    return event


# -------------------------------------------------
# DELETE EVENT
# -------------------------------------------------
@router.delete("/{event_id}", status_code=status.HTTP_200_OK)
async def delete_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if event.organizer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    await db.delete(event)
    await db.commit()
    return {"detail": "Event deleted successfully"}


# -------------------------------------------------
# PUBLISH EVENT
# -------------------------------------------------
@router.put("/{event_id}/publish", response_model=EventResponse)
async def publish_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if event.organizer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    event.status = "PUBLISHED"
    await db.commit()
    await db.refresh(event)
    return event


# -------------------------------------------------
# CLOSE EVENT
# -------------------------------------------------
@router.put("/{event_id}/close", response_model=EventResponse)
async def close_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if event.organizer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    event.status = "CLOSED"
    await db.commit()
    await db.refresh(event)
    return event
