# Implements admin reporting endpoints for revenue, best-sellers, and low stock.
from datetime import datetime
from decimal import Decimal
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import require_admin
from app.database import get_db
from app.models import Order, OrderLineItem, OrderStatus, Product, User
from app.schemas import SalesReport

router = APIRouter(prefix='/reports', tags=['reports'])

@router.get('/sales', response_model=SalesReport)
async def sales_report(start_date: datetime | None = Query(default=None), end_date: datetime | None = Query(default=None), db: AsyncSession = Depends(get_db), _: User = Depends(require_admin)):
    valid_statuses = [OrderStatus.paid, OrderStatus.fulfilled, OrderStatus.shipped, OrderStatus.delivered, OrderStatus.returned]
    revenue_query = select(func.coalesce(func.sum(Order.total), 0)).where(Order.status.in_(valid_statuses))
    if start_date:
        revenue_query = revenue_query.where(Order.created_at >= start_date)
    if end_date:
        revenue_query = revenue_query.where(Order.created_at <= end_date)
    total_revenue = (await db.execute(revenue_query)).scalar_one()
    best_query = select(Product.id, Product.name, Product.sku, func.coalesce(func.sum(OrderLineItem.quantity), 0).label('units_sold')).join(OrderLineItem, Product.id == OrderLineItem.product_id).join(Order, Order.id == OrderLineItem.order_id).where(Order.status.in_(valid_statuses)).group_by(Product.id).order_by(func.sum(OrderLineItem.quantity).desc()).limit(10)
    best = [{'product_id': str(row.id), 'name': row.name, 'sku': row.sku, 'units_sold': int(row.units_sold)} for row in (await db.execute(best_query)).all()]
    low_stock = (await db.execute(select(Product).where(Product.quantity_in_stock <= Product.low_stock_threshold).order_by(Product.quantity_in_stock.asc()))).scalars().all()
    return SalesReport(total_revenue=Decimal(total_revenue), best_selling_products=best, low_stock_products=low_stock)
