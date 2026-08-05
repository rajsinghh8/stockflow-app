# Implements authentication endpoints for registration, login, and current user profile.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import get_current_user
from app.core.security import create_access_token, get_password_hash, verify_password
from app.database import get_db
from app.models import Role, User
from app.schemas import LoginRequest, Token, UserCreate, UserRead

router = APIRouter(prefix='/auth', tags=['auth'])

@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
        role=Role.customer,
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail='Email already registered') from exc
    await db.refresh(user)
    return user

@router.post('/login', response_model=Token)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email.lower(), User.is_active.is_(True)))
    user = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    return Token(access_token=create_access_token(str(user.id)))

@router.get('/me', response_model=UserRead)
async def me(current_user: User = Depends(get_current_user)):
    return current_user
