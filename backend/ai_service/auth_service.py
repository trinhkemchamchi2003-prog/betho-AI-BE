import logging
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.models import User, RefreshTokenDB
from ..config.common import create_name_user
from ..config.jwt import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
)
logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, email: str, password: str):
        # 1. check email exists
        stmt = select(User).where(User.email == email)
        res = await self.db.execute(stmt)
        existing_user = res.scalar_one_or_none()

        if existing_user:
            raise ValueError("Email already exists")

        # 2. create user
        hashed_pw = get_password_hash(password)
        logger.info(hashed_pw)
        name = create_name_user()
        user = User(email=email, password=hashed_pw, name=name)

        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "created_at": datetime.now(timezone.utc),
        }

    async def login(self, email: str, password: str):
        stmt = select(User).where(User.email == email)
        res = await self.db.execute(stmt)
        user = res.scalar_one_or_none()

        if not user or not verify_password(password, user.password):
            raise ValueError("Invalid email or password")
        accessToken = create_access_token(user.id, user.name, user.email)
        refreshToken, jti, exp = create_refresh_token(user.id, user.name, user.email)
        print(refreshToken)

        # save refresh token
        refresh_token = RefreshTokenDB(
        jti=jti,
        user_id=user.id,
        expired_at=exp,
        )
        print(exp)

        self.db.add(refresh_token)
        await self.db.commit()

        return {
            "access_token": accessToken,
            "refresh_token": refreshToken,
            "token_type": "bearer",
        }
