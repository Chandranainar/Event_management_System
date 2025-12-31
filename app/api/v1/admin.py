from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List
from sqlalchemy.orm import selectinload

# Standardized imports using your established aliases
from app.core.database import get_db as get_async_session
from app.api.v1.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.request import ManagerRequest
from app.schemas.request import OrganizerRequestOut, ManagerRequestUpdate
from app.schemas.user import UserUpdate
router = APIRouter()
 # Import the new schema

# ... (Keep existing stats and request logic) ...

# --- UPDATE USER INFO ---
@router.patch("/users/{user_id}/edit")
async def edit_user_info(
    user_id: int,
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):
    # 1. Security Check
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 2. Find the user
    res = await db.execute(select(User).where(User.id == user_id))
    user_to_edit = res.scalar_one_or_none()

    if not user_to_edit:
        raise HTTPException(status_code=404, detail="User not found")

    # 3. Update only the fields provided
    user_data = update_data.model_dump(exclude_unset=True)
    for key, value in user_data.items():
        setattr(user_to_edit, key, value)

    db.add(user_to_edit)
    await db.commit()
    await db.refresh(user_to_edit)
    return user_to_edit

# --- DELETE USER ---
@router.delete("/users/{user_id}/delete")
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):  
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Check if user exists
    res = await db.execute(select(User).where(User.id == user_id))
    user_obj = res.scalar_one_or_none()
    
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")

    # Perform deletion
    await db.delete(user_obj)
    await db.commit()
    
    return {"message": f"User {user_id} has been permanently deleted"}
# --- 1. SYSTEM STATS ---
@router.get("/stats", tags=["Admin Dashboard"])
async def get_system_stats(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Efficiently count records using scalar
    total_users = await db.scalar(select(func.count(User.id)))
    total_managers = await db.scalar(
        select(func.count(User.id)).where(User.role == UserRole.EVENT_MANAGER)
    )

    return {
        "total_users": total_users,
        "total_managers": total_managers
    }

# --- 2. USER MANAGEMENT ---
@router.get("/users", tags=["Admin Management"])
async def get_all_users(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    result = await db.execute(select(User))
    return result.scalars().all()


@router.get("/managers", tags=["Admin Management"])
async def get_all_managers(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(
        select(User)
        .options(selectinload(User.manager_request))
        .where(User.role == UserRole.EVENT_MANAGER)
    )
    return result.scalars().unique().all()

# --- 3. PENDING REQUESTS (WITH JOIN) ---
@router.get("/requests/pending", tags=["Admin Approval"])
async def list_pending_requests(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Join ManagerRequest with User to provide details like names for the table
    query = (
        select(ManagerRequest, User)
        .join(User, ManagerRequest.user_id == User.id)
        .where(ManagerRequest.status == "pending")
    )
    
    result = await db.execute(query)
    
    return [
        {
            "id": req.id,
            "user_id": user.id,
            "organization_name": req.organization_name,
            "organization_id": req.organization_id,
            "id_proof_path": req.id_proof_path,
            "status": req.status,
            "reason": req.reason
        }
        for req, user in result
    ]

# --- 4. APPROVE/REJECT PROCESS ---
@router.patch("/requests/{request_id}/process", tags=["Admin Approval"])
async def process_manager_request(
    request_id: int,
    update_data: ManagerRequestUpdate,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Find the Request
    res = await db.execute(select(ManagerRequest).where(ManagerRequest.id == request_id))
    request_obj = res.scalar_one_or_none()
    
    if not request_obj:
        raise HTTPException(status_code=404, detail="Request not found")

    # Update Status
    new_status = update_data.status.lower()
    request_obj.status = new_status
    
    # Logic: Upgrade User Role to EVENT_MANAGER if approved
    if new_status == "approved":
        user_res = await db.execute(select(User).where(User.id == request_obj.user_id))
        user_obj = user_res.scalar_one_or_none()
        
        if user_obj:
            user_obj.role = UserRole.EVENT_MANAGER
            db.add(user_obj)

    db.add(request_obj)
    await db.commit()
    await db.refresh(request_obj)
    
    return {"message": f"User request has been {new_status}"}