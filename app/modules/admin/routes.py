from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.middleware.role_middleware import require_role
from app.modules.admin.controller import AdminController
from app.modules.admin.schema import GymListResponse
from app.modules.auth.models import User

admin_routes: APIRouter = APIRouter()
admin_controller: AdminController = AdminController()


@admin_routes.get("/index", response_model=GymListResponse)
def index(
    user: User = Depends(require_role("super_admin")),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    """List all gyms.

    Only users with the `super_admin` role can access this route.

    Returns a success flag, a message and the list of gyms
    (`data` is null when there are no gyms).
    """
    return admin_controller.index(db)

@admin_routes.post("/create")
def create(
    user: Annotated[User,Depends(require_role("super_admin"))],
    db: Annotated[Session, Depends(get_db)],
):
    """ Create Gym.
    Only users with `super_admin` role can access this route
    """
    return admin_controller.create(user,db)