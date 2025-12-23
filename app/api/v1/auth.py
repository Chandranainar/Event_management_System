from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.auth_service import create_user, authenticate_user
from app.core.security import verify_password, create_access_token
from app.schemas.user import UserCreate, UserResponse, UserUpdateSchema
from app.models.user import User,UserRole
from app.api.v1.dependencies import get_current_user
from sqlalchemy import select, func
from app.models.request import ManagerRequest
from app.schemas.user import RequestCreate

router = APIRouter()
@router.post("/request-manager")
async def request_manager_access(
    request_data: RequestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Check if already a manager
    if current_user.role == UserRole.EVENT_MANAGER:
        raise HTTPException(status_code=400, detail="You are already a Manager")

    # 2. Check if request already exists
    query = await db.execute(select(ManagerRequest).where(ManagerRequest.user_id == current_user.id))
    existing_request = query.scalars().first()

    if existing_request:
        if existing_request.status == "pending":
            raise HTTPException(status_code=400, detail="Request already under review")
        if existing_request.status == "approved":
            raise HTTPException(status_code=400, detail="You are already approved")

    # 3. Create new request
    new_request = ManagerRequest(
        user_id=current_user.id,
        reason=request_data.reason,
        status="pending"
    )
    db.add(new_request)
    await db.commit()
    return {"message": "Application submitted successfully"}


@router.get("/stats")
async def get_system_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Security: Only Admins should see global system stats
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Count Users
    user_count_query = await db.execute(
        select(func.count()).select_from(User).where(func.lower(User.role) == UserRole.USER)
    )
    user_count = user_count_query.scalar()

    # Count Managers
    manager_count_query = await db.execute(
        select(func.count()).select_from(User).where(func.lower(User.role) == UserRole.EVENT_MANAGER)
    )
    manager_count = manager_count_query.scalar()

    return {
        "total_users": user_count,
        "total_managers": manager_count
    }


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    return await create_user(db, user_in)

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await authenticate_user(db, form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(subject=user.email, role=user.role)
    return {"access_token": access_token, "token_type": "bearer"}

@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int, 
    user_update: UserUpdateSchema, # We will define this schema below
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(select(User).where(User.id == user_id))
    db_user = result.scalars().first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update only the fields provided
    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)

    await db.commit()
    await db.refresh(db_user)
    return db_user



@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int, # Use str if you already switched to UUID
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(select(User).where(User.id == user_id))
    user_to_delete = result.scalars().first()

    if not user_to_delete:
        raise HTTPException(status_code=404, detail="User not found")

    await db.delete(user_to_delete)
    await db.commit()
    return None


@router.put("/admin/requests/{request_id}/approve")
async def approve_manager_request(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 1. Fetch the Request
    result = await db.execute(select(ManagerRequest).where(ManagerRequest.id == request_id))
    request_entry = result.scalars().first()
    
    if not request_entry:
        raise HTTPException(status_code=404, detail="Request not found")

    # 2. Fetch the User associated with the request
    user_result = await db.execute(select(User).where(User.id == request_entry.user_id))
    user_to_promote = user_result.scalars().first()

    # 3. Perform the Updates
    request_entry.status = "approved"
    user_to_promote.role = UserRole.EVENT_MANAGER  # <--- MAGIC HAPPENS HERE

    await db.commit()
    return {"message": f"User {user_to_promote.name} promoted to Manager"}
@router.put("/admin/users/{user_id}/revoke")
async def revoke_manager_role(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(select(User).where(User.id == user_id))
    target_user = result.scalars().first()

    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Reset role to simple user
    target_user.role = UserRole.USER
    
    # Optional: Delete their request history so they can apply again later?
    # Or set status to 'revoked'. For now, let's just change the role.
    
    await db.commit()
    return {"message": "Manager role revoked. User is now a regular participant."}
@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """
    Fetch the current logged-in user's details.
    """
    return current_user
