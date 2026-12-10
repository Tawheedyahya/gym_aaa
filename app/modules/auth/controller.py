from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security.jwt_handler import (  # wherever these live
    create_token,
    verify_password,
)
from app.modules.auth.models import User


class AuthController:
    def login(self, email: str, password: str, db: Session) -> dict:
        invalid = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

        user = db.query(User).filter(User.email == email).first()
        if user is None or not verify_password(password, user.password):
            raise invalid

        if user.is_suspended:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Account suspended")

        token = create_token({"sub": str(user.id), "role": user.role})
        return {"access_token": token, "token_type": "bearer"}