from typing import Annotated

from fastapi import APIRouter, Depends, Form, Header, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security.jwt_handler import current_user
from app.core.security.turnstile import verify_turnstile
from app.modules.auth.controller import AuthController
from app.modules.auth.models import User
from app.modules.auth.request import RefreshRequest
from app.modules.auth.schemas import UserResponse

auth_routes = APIRouter()
auth_controller = AuthController()
def get_is_mobile(
    request: Request,
    x_client: Annotated[str | None, Header()] = None,
) -> bool:
    wants_mobile = (x_client or "").lower() == "mobile"
    from_browser = request.headers.get("origin") is not None
    return wants_mobile and not from_browser

@auth_routes.post(
    "/login",
    status_code=status.HTTP_200_OK,
    summary="Login",
    description="Login with email and password. Returns a JWT access token.",
    response_description="JWT access token",
    responses={
        401: {"description": "Invalid email or password"},
        403: {"description": "Account suspended"},
    },
)
@auth_routes.post("/login")
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    is_mobile: Annotated[bool, Depends(get_is_mobile)],
    # turnstile_token: Annotated[str, Form(alias="cf-turnstile-response")],
):
    # await verify_turnstile(turnstile_token)
    return await auth_controller.login(
        form.username, form.password, db, response, is_mobile
    )


@auth_routes.get("/me")
def me(user: Annotated[User, Depends(current_user)]) -> UserResponse:
     return UserResponse.model_validate(user)

@auth_routes.post("/refresh")
async def refresh(payload: RefreshRequest,db: Annotated[Session,Depends(get_db)]):
    return await auth_controller.refresh(payload.refresh_token,db)