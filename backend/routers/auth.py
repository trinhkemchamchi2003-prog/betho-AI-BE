from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from ..ai_service.auth_service import AuthService
from ..database.connection import get_db
from backend.config.common import APIResponse

router = APIRouter()


# ---- Request models ----
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/register", response_model=APIResponse[dict])
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    try:
        data = await service.register(req.email, req.password)

        return APIResponse(
            success=True,
            message="Register successful",
            data=data,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=APIResponse[dict])
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    try:
        data = await service.login(req.email, req.password)

        return APIResponse(
            success=True,
            message="Login successful",
            data=data,
        )
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
