# Implements admin discount-code management endpoints.
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import require_admin
from app.database import get_db
from app.models import DiscountCode, User
from app.schemas import DiscountCodeCreate, DiscountCodeRead, DiscountCodeUpdate

router = APIRouter(prefix='/discount-codes', tags=['discount-codes'])

@router.post('', response_model=DiscountCodeRead, status_code=status.HTTP_201_CREATED)
async def create_discount(payload: DiscountCodeCreate, db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    if payload.expiration_date <= datetime.now(timezone.utc):
        raise HTTPException(status_code=422, detail='Expiration date must be in the future')
    discount = DiscountCode(**payload.model_dump())
    db.add(discount)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail='Discount code already exists') from exc
    await db.refresh(discount)
    return discount

@router.get('', response_model=list[DiscountCodeRead])
async def list_discounts(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    result = await db.execute(select(DiscountCode).order_by(DiscountCode.created_at.desc()).offset(offset).limit(limit))
    return result.scalars().all()

@router.get('/{discount_id}', response_model=DiscountCodeRead)
async def get_discount(discount_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    discount = await db.get(DiscountCode, discount_id)
    if not discount:
        raise HTTPException(status_code=404, detail='Discount code not found')
    return discount

@router.patch('/{discount_id}', response_model=DiscountCodeRead)
async def update_discount(discount_id: uuid.UUID, payload: DiscountCodeUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    discount = await db.get(DiscountCode, discount_id)
    if not discount:
        raise HTTPException(status_code=404, detail='Discount code not found')
    data = payload.model_dump(exclude_unset=True)
    if 'code' in data and data['code']:
        data['code'] = data['code'].strip().upper()
    for key, value in data.items():
        setattr(discount, key, value)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail='Discount code already exists') from exc
    await db.refresh(discount)
    return discount

@router.delete('/{discount_id}', response_model=DiscountCodeRead)
async def deactivate_discount(discount_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    discount = await db.get(DiscountCode, discount_id)
    if not discount:
        raise HTTPException(status_code=404, detail='Discount code not found')
    discount.active = False
    await db.commit()
    await db.refresh(discount)
    return discount
