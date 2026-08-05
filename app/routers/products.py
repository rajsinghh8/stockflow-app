# Implements product catalog and low-stock inventory endpoints.
import uuid
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import require_admin, require_staff_or_admin
from app.database import get_db
from app.models import Product, User
from app.schemas import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix='/products', tags=['products'])

@router.post('', response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def create_product(payload: ProductCreate, db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    product = Product(**payload.model_dump())
    db.add(product)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail='SKU already exists') from exc
    await db.refresh(product)
    return product

@router.get('', response_model=list[ProductRead])
async def list_products(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), include_inactive: bool = False, db: AsyncSession = Depends(get_db)):
    query = select(Product).order_by(Product.created_at.desc()).offset(offset).limit(limit)
    if not include_inactive:
        query = query.where(Product.active.is_(True))
    result = await db.execute(query)
    return result.scalars().all()

@router.get('/low-stock', response_model=list[ProductRead])
async def low_stock(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db), _: User = Depends(require_staff_or_admin)):
    result = await db.execute(select(Product).where(Product.quantity_in_stock <= Product.low_stock_threshold).order_by(Product.quantity_in_stock.asc()).offset(offset).limit(limit))
    return result.scalars().all()

@router.get('/{product_id}', response_model=ProductRead)
async def get_product(product_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail='Product not found')
    return product

@router.patch('/{product_id}', response_model=ProductRead)
async def update_product(product_id: uuid.UUID, payload: ProductUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail='Product not found')
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail='SKU already exists') from exc
    await db.refresh(product)
    return product

@router.delete('/{product_id}', response_model=ProductRead)
async def deactivate_product(product_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail='Product not found')
    product.active = False
    await db.commit()
    await db.refresh(product)
    return product
