from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.fastapi import GraphQLRouter

from app.core.database import get_db
from app.core.security.jwt_handler import optional_current_user
from app.modules.admin.gql.queries import schema
from app.modules.auth.models import User


def get_context(
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User | None, Depends(optional_current_user)],
):
    return {
        "db": db,
        "user": user,
    }

graphql_router = GraphQLRouter(
    schema, context_getter=get_context, allow_queries_via_get=False
)