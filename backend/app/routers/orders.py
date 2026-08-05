# Implements order placement, lifecycle transitions, cancellation, and retrieval endpoints.
import uuid
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.auth import get_current_user, require_staff_or_admin
from app.database import get_db
from app.models import DiscountCode, DiscountType, Order, OrderLineItem, OrderStatus, Product, Role, User
from app.schemas import OrderCreate, OrderRead, OrderStatusUpdate

router = APIRouter(prefix='/orders', tags=['orders'])
MONEY = Decimal('0.01')

def qmoney(value: Decimal) -> Decimal:
    return value.quantize(MONEY, rounding=ROUND_HALF_UP)

async def _load_order(db: AsyncSession, order_id: uuid.UUID) -> Order:
    result = await db.execute(select(Order).options(selectinload(Order.line_items)).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail='Order not found')
    return order

def _assert_order_access(order: Order, user: User) -> None:
    if user.role == Role.customer and order.customer_id != user.id:
        raise HTTPException(status_code=404, detail='Order not found')

@router.post('', response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(payload: OrderCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    requested: dict[uuid.UUID, int] = {}
    for item in payload.items:
        requested[item.product_id] = requested.get(item.product_id, 0) + item.quantity
    products_result = await db.execute(select(Product).where(Product.id.in_(requested.keys())).with_for_update())
    products = {p.id: p for p in products_result.scalars().all()}
    if set(products.keys()) != set(requested.keys()):
        raise HTTPException(status_code=422, detail='One or more products do not exist')
    subtotal = Decimal('0.00')
    for product_id, quantity in requested.items():
        product = products[product_id]
        if not product.active:
            raise HTTPException(status_code=422, detail=f'Product {product.sku} is inactive')
        if product.quantity_in_stock < quantity:
            raise HTTPException(status_code=409, detail=f'Insufficient stock for {product.sku}')
        subtotal += qmoney(product.price * quantity)
    discount = None
    discount_amount = Decimal('0.00')
    if payload.discount_code:
        result = await db.execute(select(DiscountCode).where(DiscountCode.code == payload.discount_code.strip().upper()).with_for_update())
        discount = result.scalar_one_or_none()
        now = datetime.now(timezone.utc)
        if not discount or not discount.active:
            raise HTTPException(status_code=422, detail='Discount code is invalid')
        if discount.expiration_date <= now:
            raise HTTPException(status_code=422, detail='Discount code has expired')
        if discount.times_used >= discount.usage_limit:
            raise HTTPException(status_code=409, detail='Discount code usage limit reached')
        if discount.type == DiscountType.percentage:
            discount_amount = qmoney(subtotal * (discount.value / Decimal('100')))
        else:
            discount_amount = qmoney(discount.value)
        if discount_amount > subtotal:
            discount_amount = subtotal
    total = qmoney(subtotal - discount_amount)
    for product_id, quantity in requested.items():
        products[product_id].quantity_in_stock -= quantity
    if discount:
        discount.times_used += 1
    order = Order(customer_id=current_user.id, discount_code_id=discount.id if discount else None, shipping_address=payload.shipping_address, subtotal=qmoney(subtotal), discount_amount=discount_amount, total=total)
    db.add(order)
    await db.flush()
    for product_id, quantity in requested.items():
        db.add(OrderLineItem(order_id=order.id, product_id=product_id, quantity=quantity, price_at_order=products[product_id].price))
    await db.commit()
    return await _load_order(db, order.id)

@router.get('', response_model=list[OrderRead])
async def list_orders(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = select(Order).options(selectinload(Order.line_items)).order_by(Order.created_at.desc()).offset(offset).limit(limit)
    if current_user.role == Role.customer:
        query = query.where(Order.customer_id == current_user.id)
    result = await db.execute(query)
    return result.scalars().all()

@router.get('/{order_id}', response_model=OrderRead)
async def get_order(order_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = await _load_order(db, order_id)
    _assert_order_access(order, current_user)
    return order

@router.post('/{order_id}/pay', response_model=OrderRead)
async def pay_order(order_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = await _load_order(db, order_id)
    _assert_order_access(order, current_user)
    if order.status != OrderStatus.pending:
        raise HTTPException(status_code=409, detail='Only pending orders can be paid')
    order.status = OrderStatus.paid
    await db.commit()
    return await _load_order(db, order_id)

@router.patch('/{order_id}/status', response_model=OrderRead)
async def update_order_status(order_id: uuid.UUID, payload: OrderStatusUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_staff_or_admin)):
    order = await _load_order(db, order_id)
    allowed = {
        OrderStatus.pending: {OrderStatus.paid, OrderStatus.cancelled},
        OrderStatus.paid: {OrderStatus.fulfilled, OrderStatus.cancelled},
        OrderStatus.fulfilled: {OrderStatus.shipped},
        OrderStatus.shipped: {OrderStatus.delivered},
        OrderStatus.delivered: {OrderStatus.returned},
    }
    if payload.status not in allowed.get(order.status, set()):
        raise HTTPException(status_code=409, detail=f'Cannot transition from {order.status.value} to {payload.status.value}')
    if payload.status == OrderStatus.cancelled:
        await _restore_stock(order, db)
    order.status = payload.status
    await db.commit()
    return await _load_order(db, order_id)

async def _restore_stock(order: Order, db: AsyncSession) -> None:
    ids = [li.product_id for li in order.line_items]
    result = await db.execute(select(Product).where(Product.id.in_(ids)).with_for_update())
    products = {p.id: p for p in result.scalars().all()}
    for item in order.line_items:
        products[item.product_id].quantity_in_stock += item.quantity

@router.post('/{order_id}/cancel', response_model=OrderRead)
async def cancel_order(order_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = await _load_order(db, order_id)
    _assert_order_access(order, current_user)
    if order.status not in {OrderStatus.pending, OrderStatus.paid}:
        raise HTTPException(status_code=409, detail='Order can only be cancelled before fulfillment')
    await _restore_stock(order, db)
    order.status = OrderStatus.cancelled
    await db.commit()
    return await _load_order(db, order_id)

@router.delete('/{order_id}', response_model=OrderRead)
async def delete_order(order_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await cancel_order(order_id, db, current_user)
