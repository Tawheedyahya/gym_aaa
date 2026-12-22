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
        role = select(User).join(Role,User.role_id==Role.id).where(Role.name=="super_admin").limit(1)
        user=db.execute(role).scalar_one_or_none()
        if user:
            print("Super admin already exists")
            return
        db.add(User(email="admin@example.com", password=pwd.hash("admin123"), role_id=role.id))
        db.commit()
        print("Super admin created")
    finally:
        if own_session:
            db.close()


if __name__ == "__main__":
    seed()