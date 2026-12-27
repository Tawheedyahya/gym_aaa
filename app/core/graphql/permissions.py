import strawberry
from strawberry.permission import BasePermission


class CheckRole(BasePermission):

    required_role: str = ""

    message = "Not Authorized"

    def has_permission(
        self,
        source,
        info: strawberry.Info,
        **kwargs
    ) -> bool:

        user = info.context.get("user")

        return (
            user is not None
            and user.role is not None
            and user.role.name == self.required_role
        )


class GymAdminPermission(CheckRole):
    required_role = "gym_admin"


class SuperAdminPermission(CheckRole):
    required_role = "super_admin"