from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select  # <--- NEW: Required for async queries
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.config import settings
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

# NOTICE: This function is now 'async def'
async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # --- NEW ASYNC DATABASE LOGIC ---
    # We use 'await db.execute(select(...))' instead of 'db.query(...)'
    result = await db.execute(
        select(User)
        .options(selectinload(User.manager_request))
        .where(User.email == email)
    )
    user = result.scalars().first()
    # --------------------------------
    
    if user is None:
        raise credentials_exception
        
    return user

def get_current_admin_user(current_user: User = Depends(get_current_user)):
    """
    Acts as a gatekeeper.
    1. Takes the user who is currently logged in.
    2. Checks if their role is 'admin'.
    3. If not, kicks them out (403 Forbidden).
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The user doesn't have enough privileges"
        )
    return current_user