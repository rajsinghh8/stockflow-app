# Defines SQLAlchemy ORM models and enums for StockFlow inventory and orders.
import enum
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)

class Role(str, enum.Enum):
    customer = 'customer'
    staff = 'staff'
    admin = 'admin'

class DiscountType(str, enum.Enum):
    percentage = 'percentage'
    fixed = 'fixed'

class OrderStatus(str, enum.Enum):
    pending = 'pending'
    paid = 'paid'
    fulfilled = 'fulfilled'
    shipped = 'shipped'
    delivered = 'delivered'
    cancelled = 'cancelled'
    returned = 'returned'

class ReturnStatus(str, enum.Enum):
    requested = 'requested'
    approved = 'approved'
    rejected = 'rejected'
    processed = 'processed'

class User(Base):
    __tablename__ = 'users'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[Role] = mapped_column(Enum(Role, name='role_enum'), default=Role.customer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    orders: Mapped[list['Order']] = relationship(back_populates='customer', cascade='all, delete-orphan')
    returns: Mapped[list['ReturnRecord']] = relationship(back_populates='customer')

class Product(Base):
    __tablename__ = 'products'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    sku: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    quantity_in_stock: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    low_stock_threshold: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    line_items: Mapped[list['OrderLineItem']] = relationship(back_populates='product')

class DiscountCode(Base):
    __tablename__ = 'discount_codes'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    type: Mapped[DiscountType] = mapped_column(Enum(DiscountType, name='discount_type_enum'), nullable=False)
    value: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    expiration_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    usage_limit: Mapped[int] = mapped_column(Integer, nullable=False)
    times_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    orders: Mapped[list['Order']] = relationship(back_populates='discount_code')

class Order(Base):
    __tablename__ = 'orders'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False, index=True)
    discount_code_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey('discount_codes.id'), nullable=True)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus, name='order_status_enum'), default=OrderStatus.pending, nullable=False, index=True)
    shipping_address: Mapped[str] = mapped_column(Text, nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal('0.00'), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal('0.00'), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal('0.00'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    customer: Mapped['User'] = relationship(back_populates='orders')
    discount_code: Mapped['DiscountCode | None'] = relationship(back_populates='orders')
    line_items: Mapped[list['OrderLineItem']] = relationship(back_populates='order', cascade='all, delete-orphan')
    returns: Mapped[list['ReturnRecord']] = relationship(back_populates='order')

class OrderLineItem(Base):
    __tablename__ = 'order_line_items'
    __table_args__ = (UniqueConstraint('order_id', 'product_id', name='uq_order_product'),)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('orders.id'), nullable=False, index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('products.id'), nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    price_at_order: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    order: Mapped['Order'] = relationship(back_populates='line_items')
    product: Mapped['Product'] = relationship(back_populates='line_items')
    return_items: Mapped[list['ReturnLineItem']] = relationship(back_populates='order_line_item')

class ReturnRecord(Base):
    __tablename__ = 'returns'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('orders.id'), nullable=False, index=True)
    customer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False, index=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ReturnStatus] = mapped_column(Enum(ReturnStatus, name='return_status_enum'), default=ReturnStatus.requested, nullable=False)
    restocked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    order: Mapped['Order'] = relationship(back_populates='returns')
    customer: Mapped['User'] = relationship(back_populates='returns')
    items: Mapped[list['ReturnLineItem']] = relationship(back_populates='return_record', cascade='all, delete-orphan')

class ReturnLineItem(Base):
    __tablename__ = 'return_line_items'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    return_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('returns.id'), nullable=False, index=True)
    order_line_item_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('order_line_items.id'), nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    return_record: Mapped['ReturnRecord'] = relationship(back_populates='items')
    order_line_item: Mapped['OrderLineItem'] = relationship(back_populates='return_items')
