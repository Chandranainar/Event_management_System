from app.core.rbac import Role


# ---------------------------
# Mock Current User Object
# ---------------------------
class CurrentUser:
    def __init__(self, id: str, role: Role):
        self.id = id
        self.role = role


# ---------------------------
# Auth dependency
# ---------------------------
async def get_current_user() -> CurrentUser:
    """
    TEMPORARY USER
    Replace with JWT later
    """

    return CurrentUser(
        id="event-manager-001",
        role=Role.EVENT_MANAGER
    )
