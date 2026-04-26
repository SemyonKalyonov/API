from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.base import User
from app.schemas.models import UserCreate, Token, UserOut
from app.dependencies import get_current_user
from app.utils.security import get_password_hash, verify_password, create_access_token
from app.config import get_settings
from app.main import limiter

router = APIRouter()
settings = get_settings()

@router.post("/register", response_model=UserOut, status_code=201)
@limiter.limit("10/minute")
async def register(request, user: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).filter(User.email == user.email))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Email уже зарегистрирован")
    new_user = User(email=user.email, hashed_password=get_password_hash(user.password))
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@router.post("/login", response_model=Token)
@limiter.limit("20/minute")
async def login(request, user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).filter(User.email == user.email))
    db_user = result.scalar_one_or_none()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(401, "Неверный email или пароль")
    token = create_access_token(data={"sub": db_user.email, "role": db_user.role.value})
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user