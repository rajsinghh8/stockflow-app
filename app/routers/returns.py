# Implements return request, approval, rejection, and restocking endpoints.
import uuid
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.auth import get_current_user, require_staff_or_admin
from app.database import get_db
from app.models import Order, OrderLineItem, OrderStatus, Product, ReturnLineItem, ReturnRecord, ReturnStatus, Role, User
from app.schemas import ReturnCreate, ReturnRead, ReturnStatusUpdate

router = APIRouter(prefix='/returns', tags=['returns'])

async def _load_return(db: AsyncSession, return_id: uuid.UUID) -> ReturnRecord:
    result = await db.execute(select(ReturnRecord).options(selectinload(ReturnRecord.items)).where(ReturnRecord.id == return_id))
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail='Return not found')
    return record

def _assert_return_access(record: ReturnRecord, user: User) -> None:
    if user.role == Role.customer and record.customer_id != user.id:
        raise HTTPException(status_code=404, detail='Return not found')

@router.post('', response_model=ReturnRead, status_code=status.HTTP_201_CREATED)
async def create_return(payload: ReturnCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    order_result = await db.execute(select(Order).options(selectinload(Order.line_items)).where(Order.id == payload.order_id))
    order = order_result.scalar_one_or_none()
    if not order or (current_user.role == Role.customer and order.customer_id != current_user.id):
        raise HTTPException(status_code=404, detail='Order not found')
    if order.status != OrderStatus.delivered:
        raise HTTPException(status_code=409, detail='Only delivered orders can be returned')
    line_items = {li.id: li for li in order.line_items}
    requested: dict[uuid.UUID, int] = {}
    for item in payload.items:
        if item.order_line_item_id not in line_items:
            raise HTTPException(status_code=422, detail='Return item is not part of this order')
        requested[item.order_line_item_id] = requested.get(item.order_line_item_id, 0) + item.quantity
    for line_id, quantity in requested.items():
        if quantity > line_items[line_id].quantity:
            raise HTTPException(status_code=422, detail='Return quantity exceeds ordered quantity')
    record = ReturnRecord(order_id=order.id, customer_id=order.customer_id, reason=payload.reason)
    db.add(record)
    await db.flush()
    for line_id, quantity in requested.items():
        db.add(ReturnLineItem(return_id=record.id, order_line_item_id=line_id, quantity=quantity))
    await db.commit()
    return await _load_return(db, record.id)

@router.get('', response_model=list[ReturnRead])
async def list_returns(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = select(ReturnRecord).options(selectinload(ReturnRecord.items)).order_by(ReturnRecord.created_at.desc()).offset(offset).limit(limit)
    if current_user.role == Role.customer:
        query = query.where(ReturnRecord.customer_id == current_user.id)
    result = await db.execute(query)
    return result.scalars().all()

@router.get('/{return_id}', response_model=ReturnRead)
async def get_return(return_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = await _load_return(db, return_id)
    _assert_return_access(record, current_user)
    return record

@router.patch('/{return_id}', response_model=ReturnRead)
async def update_return(return_id: uuid.UUID, payload: ReturnStatusUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_staff_or_admin)):
    record = await _load_return(db, return_id)
    if record.status in {ReturnStatus.rejected, ReturnStatus.processed}:
        raise HTTPException(status_code=409, detail='Return is already closed')
    if payload.status == ReturnStatus.approved:
        record.status = ReturnStatus.processed
        if not record.restocked:
            line_ids = [item.order_line_item_id for item in record.items]
            line_result = await db.execute(select(OrderLineItem).where(OrderLineItem.id.in_(line_ids)))
            lines = {li.id: li for li in line_result.scalars().all()}
            product_ids = [li.product_id for li in lines.values()]
            product_result = await db.execute(select(Product).where(Product.id.in_(product_ids)).with_for_update())
            products = {p.id: p for p in product_result.scalars().all()}
            for item in record.items:
                line = lines[item.order_line_item_id]
                products[line.product_id].quantity_in_stock += item.quantity
            order = await db.get(Order, record.order_id)
            if order:
                order.status = OrderStatus.returned
            record.restocked = True
    elif payload.status == ReturnStatus.rejected:
        record.status = ReturnStatus.rejected
    else:
        record.status = payload.status
    await db.commit()
    return await _load_return(db, return_id)

@router.delete('/{return_id}', response_model=ReturnRead)
async def delete_return(return_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = await _load_return(db, return_id)
    _assert_return_access(record, current_user)
    if record.status != ReturnStatus.requested:
        raise HTTPException(status_code=409, detail='Only requested returns can be withdrawn')
    record.status = ReturnStatus.rejected
    await db.commit()
    return await _load_return(db, return_id)
