from enum import Enum
from fastapi import Depends, HTTPException, status


# ---------------------------
# Role Enum
# ---------------------------
class Role(str, Enum):
    ADMIN = "ADMIN"
    EVENT_MANAGER = "EVENT_MANAGER"
    USER = "USER"


# ---------------------------
# Role checker dependency
# ---------------------------
def require_roles(*roles: Role):
    def checker(current_user=Depends(lambda: None)):
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unauthorized"
            )

        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

        return True

    return checker
