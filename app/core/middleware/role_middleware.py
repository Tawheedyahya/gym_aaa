from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException

from app.core.security.jwt_handler import current_user
from app.modules.auth.models import User

ROLES: list[str] = ["super_admin", "gym_admin"]


def require_role(*roles: str) -> Callable[[User], User]:
    """Allow only users who have one of the given roles.

    Args:
        *roles: Allowed role names.

    Returns:
        A dependency that returns the current user,
        or raises 403 if the role is not allowed.
    """

    def dependency(
        user: Annotated[User, Depends(current_user)],
    ) -> User:
        """Check the current user's role."""
        if user.role is None or user.role.name not in roles:
            raise HTTPException(403, "Not Authorized")
        return user

    return dependency