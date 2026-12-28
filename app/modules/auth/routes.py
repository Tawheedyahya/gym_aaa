from typing import Annotated

from fastapi import (
    APIRouter,
    Cookie,
    Depends,
    Form,
    Header,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi.security import HTTPAuthorizationCredentials, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config.log_master import auth_log
from app.core.database import get_db
from app.core.security.jwt_handler import bearer_scheme, current_user
from app.core.security.turnstile import verify_turnstile
from app.modules.auth.controller import AuthController
from app.modules.auth.models import User
from app.modules.auth.schemas import UserResponse

auth_routes = APIRouter()
auth_controller = AuthController()

def get_is_mobile(
    request: Request,
    x_client: Annotated[str | None, Header()] = None,
) -> bool:
    wants_mobile = (x_client or "").lower() == "mobile"
    from_browser = request.headers.get("origin") is not None
    if wants_mobile and from_browser:
        auth_log.warning("Mobile header ignored: request has Origin header")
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
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    is_mobile: Annotated[bool, Depends(get_is_mobile)],
    # turnstile_token: Annotated[str, Form(alias="cf-turnstile-response")],
):
    # await verify_turnstile(turnstile_token)
    auth_log.info("Login attempt ip=%s", request.client.host if request.client else None)
    print(auth_log.handlers)  
    return await auth_controller.login(
        form.username, form.password, db, response, is_mobile
    )


@auth_routes.get("/me")
def me(user: Annotated[User, Depends(current_user)]) -> UserResponse:
     auth_log.info("Profile read user_id=%s", user.id)
     return UserResponse.model_validate(user)

@auth_routes.post("/refresh")
async def refresh(
    request: Request,
    response: Response,  # add this
    db: Annotated[Session, Depends(get_db)],
    is_mobile: Annotated[bool, Depends(get_is_mobile)],
    header_token: Annotated[
        str | None, Header(alias="refresh_token", convert_underscores=False)
    ] = None,
    cookie_token: Annotated[str | None, Cookie(alias="refresh_token")] = None,
):
    auth_log.info("Refresh attempt ip=%s", request.client.host if request.client else None)

    token = header_token if is_mobile else cookie_token
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Refresh token missing")

    return await auth_controller.refresh(token, db, response, is_mobile)

@auth_routes.post("/logout")
async def logout(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    user: Annotated[User, Depends(current_user)],
    cookie_token: Annotated[str | None, Cookie(alias="refresh_token")] = None,  # web
    header_token: Annotated[str | None, Header(alias="X-Refresh-Token")] = None,  # mobile
):
    refresh_token = cookie_token or header_token
    if not refresh_token:
        raise HTTPException(401, "Refresh token missing")

    return await auth_controller.logout(
        token=credentials.credentials,   # access token, without "Bearer "
        refresh_token=refresh_token,
        user_id=user.id,
        is_mobile=cookie_token is None,
    )