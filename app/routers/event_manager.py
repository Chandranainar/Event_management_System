import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from app.models import event as event_model
from app.models import registration as reg_model
from app.models import event_session as session_model
from app.schemas import event as event_schema
from app.schemas import registration as reg_schema
from app.core.database import get_async_session
from app.core.auth import get_current_user
from app.core.rbac import require_roles, Role

router = APIRouter(
    prefix="/event-manager",
    tags=["Event Manager"]
)

# ---------------------------
# Create Event
# ---------------------------
@router.post("/events", response_model=event_schema.EventResponse,
             dependencies=[Depends(require_roles(Role.EVENT_MANAGER))])
async def create_event(
    event: event_schema.EventCreate,
    current_user=Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    new_event = event_model.Event(
        title=event.title,
        description=event.description,
        event_type=event.event_type,
        capacity=event.capacity,
        organizer_id=current_user.id
    )
    session.add(new_event)
    await session.commit()
    await session.refresh(new_event)
    return new_event

# ---------------------------
# Publish Event
# ---------------------------
@router.put("/events/{event_id}/publish", dependencies=[Depends(require_roles(Role.EVENT_MANAGER))])
async def publish_event(event_id: str, current_user=Depends(get_current_user),
                        session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(event_model.Event).where(event_model.Event.id == event_id))
    event_obj = result.scalar_one_or_none()
    if not event_obj:
        raise HTTPException(status_code=404, detail="Event not found")
    if event_obj.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the event owner")
    event_obj.status = "PUBLISHED"
    session.add(event_obj)
    await session.commit()
    return {"message": "Event published successfully"}

# ---------------------------
# Close Event
# ---------------------------
@router.put("/events/{event_id}/close", dependencies=[Depends(require_roles(Role.EVENT_MANAGER))])
async def close_event(event_id: str, current_user=Depends(get_current_user),
                      session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(event_model.Event).where(event_model.Event.id == event_id))
    event_obj = result.scalar_one_or_none()
    if not event_obj:
        raise HTTPException(status_code=404, detail="Event not found")
    if event_obj.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the event owner")
    event_obj.status = "CLOSED"
    session.add(event_obj)
    await session.commit()
    return {"message": "Event closed successfully"}

# ---------------------------
# Create Event Session
# ---------------------------
@router.post("/events/{event_id}/sessions", dependencies=[Depends(require_roles(Role.EVENT_MANAGER))])
async def create_session(
    event_id: str,
    start_time: str,
    end_time: str,
    join_link: str | None = None,
    location: str | None = None,
    current_user=Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    result = await session.execute(select(event_model.Event).where(event_model.Event.id == event_id))
    event_obj = result.scalar_one_or_none()
    if not event_obj:
        raise HTTPException(status_code=404, detail="Event not found")
    if event_obj.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the event owner")

    new_session = session_model.EventSession(
        event_id=event_id,
        start_time=start_time,
        end_time=end_time,
        join_link=join_link,
        location=location
    )
    session.add(new_session)
    await session.commit()
    await session.refresh(new_session)
    return new_session

# ---------------------------
# List Registrations for Event
# ---------------------------
@router.get("/events/{event_id}/registrations", response_model=List[reg_schema.RegistrationResponse],
            dependencies=[Depends(require_roles(Role.EVENT_MANAGER))])
async def list_registrations(event_id: str, current_user=Depends(get_current_user),
                             session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(event_model.Event).where(event_model.Event.id == event_id))
    event_obj = result.scalar_one_or_none()
    if not event_obj:
        raise HTTPException(status_code=404, detail="Event not found")
    if event_obj.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the event owner")

    reg_result = await session.execute(
        select(reg_model.Registration).where(reg_model.Registration.event_id == event_id)
    )
    registrations = reg_result.scalars().all()
    return registrations

# ---------------------------
# Approve / Reject Registration
# ---------------------------
@router.patch("/registrations/{registration_id}")
async def update_registration_status(
    registration_id: str,
    status: str,
    current_user=Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    if status not in ["APPROVED", "REJECTED"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    result = await session.execute(select(reg_model.Registration).where(reg_model.Registration.id == registration_id))
    registration_obj = result.scalar_one_or_none()
    if not registration_obj:
        raise HTTPException(status_code=404, detail="Registration not found")

    # Check event ownership
    event_result = await session.execute(select(event_model.Event).where(event_model.Event.id == registration_obj.event_id))
    event_obj = event_result.scalar_one_or_none()
    if event_obj.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the event owner")

    # Capacity check if approving
    if status == "APPROVED":
        approved_count_result = await session.execute(
            select(reg_model.Registration).where(
                reg_model.Registration.event_id == registration_obj.event_id,
                reg_model.Registration.status == "APPROVED"
            )
        )
        approved_count = len(approved_count_result.scalars().all())
        if approved_count >= event_obj.capacity:
            raise HTTPException(status_code=400, detail="Event is full")

    registration_obj.status = status
    session.add(registration_obj)
    await session.commit()
    await session.refresh(registration_obj)
    return registration_obj
