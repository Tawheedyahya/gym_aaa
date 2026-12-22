from sqlalchemy import select

from app.core.database import get_db
from app.modules.auth.models import Role

ROLES = ["super_admin", "gym_admin", "users"]


def seed(db=None):
    own_session = db is None
    if own_session:
        db = next(get_db())
    try:
        existing = set(db.scalars(select(Role.name)))
        for name in ROLES:
            if name not in existing:
                db.add(Role(name=name))    # add the object
        db.commit()                        # save, no arguments
        print("Role seeder done")
    except Exception:
        db.rollback()
        raise
    finally:
        if own_session:
            db.close()


if __name__ == "__main__":
    seed()