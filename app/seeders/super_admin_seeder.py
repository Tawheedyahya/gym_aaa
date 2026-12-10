from passlib.context import CryptContext

from app.core.database import get_db
from app.modules.auth.models import User

pwd = CryptContext(schemes=["bcrypt"])


def seed(db=None):
    own_session = db is None
    if own_session:
        db = next(get_db())
    try:
        if db.query(User).filter(User.role == "super_admin").first():
            print("Super admin already exists")
            return
        db.add(User(email="admin@example.com", password=pwd.hash("admin123"), role="super_admin"))
        db.commit()
        print("Super admin created")
    finally:
        if own_session:
            db.close()


if __name__ == "__main__":
    seed()