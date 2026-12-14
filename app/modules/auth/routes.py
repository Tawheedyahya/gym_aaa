from typing import Annotated

from fastapi import APIRouter, Depends, Form, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security.jwt_handler import current_user
from app.core.security.turnstile import verify_turnstile
from app.modules.auth.controller import AuthController
from app.modules.auth.models import User
from app.modules.auth.schemas import UserResponse

auth_routes = APIRouter()
auth_controller = AuthController()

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
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    turnstile_token: Annotated[str, Form(alias="cf-turnstile-response")],
    db: Annotated[Session, Depends(get_db)],
):
    await verify_turnstile(turnstile_token)
    return await auth_controller.login(form.username, form.password, db)


@auth_routes.get("/me")
def me(user: Annotated[User, Depends(current_user)]) -> UserResponse:
     return UserResponse.model_validate(user)
