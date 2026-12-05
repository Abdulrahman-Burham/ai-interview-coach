"""Repository for User and UserProfile data access."""

from typing import Optional
from sqlalchemy.orm import Session, joinedload

from app.models.user import User, UserProfile


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        return (
            self.db.query(User)
            .options(joinedload(User.profile))
            .filter(User.id == user_id)
            .first()
        )

    def get_by_email(self, email: str) -> Optional[User]:
        return (
            self.db.query(User)
            .options(joinedload(User.profile))
            .filter(User.email == email.lower().strip())
            .first()
        )

    def create(
        self,
        email: str,
        full_name: str,
        hashed_password: str,
        preferred_language: str = "en",
    ) -> User:
        user = User(
            email=email.lower().strip(),
            full_name=full_name.strip(),
            hashed_password=hashed_password,
            preferred_language=preferred_language,
        )
        self.db.add(user)
        self.db.flush()
        profile = UserProfile(user_id=user.id)
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(user)
        return user
