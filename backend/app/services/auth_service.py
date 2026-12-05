"""Authentication and User Profile service."""

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestException, UnauthorizedException
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User, UserProfile
from app.repositories.user_repo import UserRepository
from app.schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest
from app.schemas.user import UserProfileUpdate


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    def register(self, payload: UserRegisterRequest) -> User:
        existing = self.repo.get_by_email(payload.email)
        if existing:
            raise BadRequestException("An account with this email already exists.")
        hashed = hash_password(payload.password)
        return self.repo.create(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hashed,
            preferred_language=payload.preferred_language,
        )

    def login(self, payload: UserLoginRequest) -> TokenResponse:
        user = self.repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password.")
        if not user.is_active:
            raise UnauthorizedException("Account is deactivated.")
        token = create_access_token(subject=user.id, extra_claims={"email": user.email})
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        )

    def update_profile(self, user: User, payload: UserProfileUpdate) -> User:
        if payload.full_name is not None:
            user.full_name = payload.full_name.strip()
        if payload.preferred_language is not None:
            user.preferred_language = payload.preferred_language

        profile = user.profile
        if profile is None:
            profile = UserProfile(user_id=user.id)
            self.db.add(profile)

        for field in (
            "headline",
            "target_role",
            "experience_level",
            "university",
            "bio",
            "camera_consent",
            "microphone_consent",
            "data_retention_days",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(profile, field, val)

        self.db.commit()
        self.db.refresh(user)
        return user
