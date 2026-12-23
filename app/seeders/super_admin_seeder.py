from passlib.context import CryptContext
from sqlalchemy import select

from app.core.database import get_db
from app.modules.auth.models import Role, User

pwd = CryptContext(schemes=["bcrypt"])


def seed(db=None):
    own_session = db is None
    if own_session:
        db = next(get_db())
    try:
        # 1. find the super_admin role
        role = db.execute(
            select(Role).where(Role.name == "super_admin")
        ).scalar_one_or_none()
        if role is None:
            raise RuntimeError("super_admin role missing: run role_seeder first")

        # 2. stop if a super admin already exists
        user = db.execute(
            select(User).where(User.role_id == role.id).limit(1)
        ).scalar_one_or_none()
        if user:
            print("Super admin already exists")
            return

        # 3. create it
        db.add(User(email="admin@example.com", password=pwd.hash("admin123"), role_id=role.id))
        db.commit()
        print("Super admin created")
    finally:
        if own_session:
            db.close()


if __name__ == "__main__":
    seed()