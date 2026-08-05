# Generates the complete StackFlow FastAPI backend project files.
from pathlib import Path
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)

ROOT = Path('/home/ryzen/fast_api_generator_backend/outputs/1647722f-3c54-46eb-956c-fc9f2595719b')
ENV_NAME = '.env_1647722f-3c54-46eb-956c-fc9f2595719b'
DB_URL = 'postgresql+asyncpg://myuser:mypassword@localhost:5432/gen_6bb7fd38ae'

files = {}

files['app/__init__.py'] = """# Initializes the StackFlow FastAPI application package.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
"""

files['app/database.py'] = """# Configures asynchronous SQLAlchemy database access for StackFlow.
import os
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

DEFAULT_DATABASE_URL = "postgresql+asyncpg://myuser:mypassword@localhost:5432/gen_6bb7fd38ae"

def _to_async_url(url: str) -> str:
    if url.startswith('postgresql+asyncpg://'):
        return url
    if url.startswith('postgresql://'):
        return url.replace('postgresql://', 'postgresql+asyncpg://', 1)
    return url

DATABASE_URL = _to_async_url(os.getenv('DATABASE_URL', DEFAULT_DATABASE_URL))

engine = create_async_engine(
    DATABASE_URL,
    echo=os.getenv('ECHO_SQL', 'false').lower() == 'true',
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=5,
    max_overflow=10,
)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
"""

files['app/models.py'] = r'''# Defines SQLAlchemy ORM models and enums for StockFlow inventory and orders.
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
'''

files['app/schemas.py'] = r'''# Defines Pydantic v2 schemas for StackFlow API requests and responses.
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from app.models import DiscountType, OrderStatus, ReturnStatus, Role

class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=255)
    role: Role = Role.customer

class UserCreate(UserBase):
    password: str = Field(min_length=8)

class UserRead(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    is_active: bool
    created_at: datetime

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'

class ProductBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    sku: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None
    price: Decimal = Field(gt=0, decimal_places=2)
    quantity_in_stock: int = Field(ge=0)
    low_stock_threshold: int = Field(ge=0)
    active: bool = True

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, gt=0, decimal_places=2)
    quantity_in_stock: Optional[int] = Field(default=None, ge=0)
    low_stock_threshold: Optional[int] = Field(default=None, ge=0)
    active: Optional[bool] = None

class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

class DiscountCodeBase(BaseModel):
    code: str = Field(min_length=1, max_length=80)
    type: DiscountType
    value: Decimal = Field(gt=0, decimal_places=2)
    expiration_date: datetime
    usage_limit: int = Field(gt=0)
    active: bool = True

    @field_validator('code')
    @classmethod
    def normalize_code(cls, v: str) -> str:
        return v.strip().upper()

class DiscountCodeCreate(DiscountCodeBase):
    pass

class DiscountCodeUpdate(BaseModel):
    code: Optional[str] = None
    type: Optional[DiscountType] = None
    value: Optional[Decimal] = Field(default=None, gt=0, decimal_places=2)
    expiration_date: Optional[datetime] = None
    usage_limit: Optional[int] = Field(default=None, gt=0)
    active: Optional[bool] = None

class DiscountCodeRead(DiscountCodeBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    times_used: int
    created_at: datetime
    updated_at: datetime

class OrderItemCreate(BaseModel):
    product_id: uuid.UUID
    quantity: int = Field(gt=0)

class OrderCreate(BaseModel):
    shipping_address: str = Field(min_length=5)
    items: list[OrderItemCreate] = Field(min_length=1)
    discount_code: Optional[str] = None

class OrderLineItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    price_at_order: Decimal

class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    customer_id: uuid.UUID
    discount_code_id: Optional[uuid.UUID]
    status: OrderStatus
    shipping_address: str
    subtotal: Decimal
    discount_amount: Decimal
    total: Decimal
    created_at: datetime
    updated_at: datetime
    line_items: list[OrderLineItemRead] = []

class OrderStatusUpdate(BaseModel):
    status: OrderStatus

class ReturnLineItemCreate(BaseModel):
    order_line_item_id: uuid.UUID
    quantity: int = Field(gt=0)

class ReturnCreate(BaseModel):
    order_id: uuid.UUID
    reason: str = Field(min_length=3)
    items: list[ReturnLineItemCreate] = Field(min_length=1)

class ReturnLineItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    order_line_item_id: uuid.UUID
    quantity: int

class ReturnRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    order_id: uuid.UUID
    customer_id: uuid.UUID
    reason: str
    status: ReturnStatus
    restocked: bool
    created_at: datetime
    updated_at: datetime
    items: list[ReturnLineItemRead] = []

class ReturnStatusUpdate(BaseModel):
    status: ReturnStatus

class SalesReport(BaseModel):
    total_revenue: Decimal
    best_selling_products: list[dict]
    low_stock_products: list[ProductRead]
'''

files['app/core/__init__.py'] = """# Initializes core security and authentication utilities.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
"""

files['app/core/security.py'] = r'''# Provides password hashing and JWT helpers for StackFlow.
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from jose import jwt
from passlib.context import CryptContext

SECRET_KEY = os.getenv('SECRET_KEY', 'stackflow-development-secret-change-me')
ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '30'))
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(subject: str, expires_delta: timedelta | None = None) -> str:
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    return jwt.encode({'sub': subject, 'exp': expire}, SECRET_KEY, algorithm=ALGORITHM)
'''

files['app/core/auth.py'] = r'''# Provides FastAPI authentication dependencies and role checks.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import ALGORITHM, SECRET_KEY
from app.database import get_db
from app.models import Role, User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v1/auth/login')

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Could not validate credentials', headers={'WWW-Authenticate': 'Bearer'})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str | None = payload.get('sub')
        if user_id is None:
            raise credentials_exception
    except JWTError as exc:
        raise credentials_exception from exc
    result = await db.execute(select(User).where(User.id == user_id, User.is_active.is_(True)))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception
    return user

def require_roles(*roles: Role):
    async def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Insufficient privileges')
        return current_user
    return checker

async def require_staff_or_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role not in {Role.staff, Role.admin}:
        raise HTTPException(status_code=403, detail='Staff or admin role required')
    return current_user

async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != Role.admin:
        raise HTTPException(status_code=403, detail='Admin role required')
    return current_user
'''

files['app/routers/__init__.py'] = """# Initializes API router modules for StackFlow.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
"""

files['app/routers/auth.py'] = r'''# Implements authentication endpoints for registration, login, and current user profile.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import get_current_user
from app.core.security import create_access_token, get_password_hash, verify_password
from app.database import get_db
from app.models import User
from app.schemas import LoginRequest, Token, UserCreate, UserRead

router = APIRouter(prefix='/auth', tags=['auth'])

@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    user = User(email=payload.email.lower(), full_name=payload.full_name, hashed_password=get_password_hash(payload.password), role=payload.role)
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
'''

files['app/routers/products.py'] = r'''# Implements product catalog and low-stock inventory endpoints.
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
'''

files['app/routers/discount_codes.py'] = r'''# Implements admin discount-code management endpoints.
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
'''

files['app/routers/orders.py'] = r'''# Implements order placement, lifecycle transitions, cancellation, and retrieval endpoints.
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
'''

files['app/routers/returns.py'] = r'''# Implements return request, approval, rejection, and restocking endpoints.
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
'''

files['app/routers/reports.py'] = r'''# Implements admin reporting endpoints for revenue, best-sellers, and low stock.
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
'''

files['app/main.py'] = r'''# Creates and configures the StackFlow FastAPI application.
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from fastapi import FastAPI
from app.database import Base, engine
from app import models  # noqa: F401
from app.routers import auth, discount_codes, orders, products, reports, returns

API_PREFIX = '/api/v1'

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title='StackFlow-Backend', version='0.1.0', description='StockFlow inventory and order-management backend.', lifespan=lifespan)
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(products.router, prefix=API_PREFIX)
app.include_router(discount_codes.router, prefix=API_PREFIX)
app.include_router(orders.router, prefix=API_PREFIX)
app.include_router(returns.router, prefix=API_PREFIX)
app.include_router(reports.router, prefix=API_PREFIX)

@app.get('/health')
async def health():
    return {'status': 'ok'}

@app.get('/')
async def root():
    return {'name': 'StackFlow-Backend', 'version': '0.1.0'}
'''

# seed and infra/tests/docs are appended below
files['seed.py'] = r'''# Seeds StockFlow with sample users, products, discounts, orders, and returns.
import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.security import get_password_hash
from app.database import Base, AsyncSessionLocal, engine
from app.models import DiscountCode, DiscountType, Order, OrderLineItem, OrderStatus, Product, Role, User

async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as db:
        users_count = len((await db.execute(select(User))).scalars().all())
        if users_count == 0:
            db.add_all([
                User(email='admin@stockflow.test', full_name='Admin User', hashed_password=get_password_hash('password123'), role=Role.admin),
                User(email='staff@stockflow.test', full_name='Staff User', hashed_password=get_password_hash('password123'), role=Role.staff),
                User(email='customer@stockflow.test', full_name='Customer User', hashed_password=get_password_hash('password123'), role=Role.customer),
            ])
        products_count = len((await db.execute(select(Product))).scalars().all())
        if products_count == 0:
            db.add_all([
                Product(name='Cotton T-Shirt', sku='TSHIRT-001', description='Soft cotton tee', price=Decimal('19.99'), quantity_in_stock=25, low_stock_threshold=5),
                Product(name='Canvas Tote', sku='TOTE-001', description='Reusable tote bag', price=Decimal('12.50'), quantity_in_stock=8, low_stock_threshold=10),
                Product(name='Water Bottle', sku='BOTTLE-001', description='Insulated bottle', price=Decimal('24.00'), quantity_in_stock=15, low_stock_threshold=4),
            ])
        discounts_count = len((await db.execute(select(DiscountCode))).scalars().all())
        if discounts_count == 0:
            db.add(DiscountCode(code='WELCOME10', type=DiscountType.percentage, value=Decimal('10.00'), expiration_date=datetime.now(timezone.utc)+timedelta(days=30), usage_limit=100))
        await db.commit()
        print('Seed completed')

if __name__ == '__main__':
    asyncio.run(main())
'''

files['requirements.txt'] = """fastapi
uvicorn[standard]
sqlalchemy[asyncio]
asyncpg
python-dotenv
python-jose[cryptography]
passlib[bcrypt]
bcrypt==4.0.1
pydantic
email-validator
python-multipart
greenlet
pytest
pytest-asyncio
httpx
openpyxl
python-docx
"""

files[ENV_NAME] = f"""DATABASE_URL={DB_URL}
SECRET_KEY=stackflow-development-secret-change-me
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
PORT=57137
ECHO_SQL=false
"""

files['.env.example'] = f"""DATABASE_URL={DB_URL}
SECRET_KEY=replace-with-a-secure-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
PORT=57137
ECHO_SQL=false
"""

files['start.sh'] = r'''#!/usr/bin/env bash
PORT=57137
export PORT=57137
export PYTHONUNBUFFERED=1
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -q
exec uvicorn app.main:app --host 0.0.0.0 --port 57137 --reload
'''

files['start.bat'] = r'''@echo off
set PORT=57137
set PYTHONUNBUFFERED=1
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt -q
uvicorn app.main:app --host 0.0.0.0 --port 57137 --reload
'''

files['Dockerfile'] = r'''FROM python:3.11-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PORT=57137
WORKDIR /app
RUN adduser --disabled-password --gecos "" appuser
COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY . .
USER appuser
EXPOSE 57137
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:57137/health', timeout=3)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "57137"]
'''

files['docker-compose.yml'] = r'''services:
  api:
    build: .
    ports:
      - "57137:57137"
    env_file:
      - .env_1647722f-3c54-46eb-956c-fc9f2595719b
    depends_on:
      - db
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: myuser
      POSTGRES_PASSWORD: mypassword
      POSTGRES_DB: gen_6bb7fd38ae
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
volumes:
  postgres_data:
'''

files['Makefile'] = r'''PORT=57137
.PHONY: install run test seed
install:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
run:
	chmod +x ./start.sh && PORT=57137 bash ./start.sh
test:
	pytest tests/ -v --tb=short
seed:
	python3 seed.py
'''

files['pytest.ini'] = """[pytest]
asyncio_mode = auto
asyncio_default_fixture_loop_scope = session
"""
files['tests/__init__.py'] = """# Initializes the StackFlow pytest package.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
"""
files['tests/utils/__init__.py'] = """# Initializes reusable test utility helpers.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
"""

files['tests/conftest.py'] = r'''# Provides async PostgreSQL fixtures for StackFlow API tests.
import asyncio
import os
from urllib.parse import urlparse
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
import asyncpg
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from app.database import Base, get_db
from app.main import app
from app.models import *  # noqa: F401,F403

MAIN_DB_URL = os.getenv('DATABASE_URL', '')
_parts = MAIN_DB_URL.rsplit('/', 1)
TEST_DB_URL = (_parts[0] + '/' + _parts[1] + '_test') if len(_parts) == 2 else MAIN_DB_URL

def _asyncpg_url(url: str, database: str | None = None) -> str:
    parsed = urlparse(url.replace('postgresql+asyncpg://', 'postgresql://'))
    db = database if database is not None else parsed.path.lstrip('/')
    auth = ''
    if parsed.username:
        auth = parsed.username
        if parsed.password:
            auth += ':' + parsed.password
        auth += '@'
    return f'postgresql://{auth}{parsed.hostname}:{parsed.port or 5432}/{db}'

async def _ensure_database(url: str) -> None:
    parsed = urlparse(url.replace('postgresql+asyncpg://', 'postgresql://'))
    dbname = parsed.path.lstrip('/')
    admin_url = _asyncpg_url(url, 'postgres')
    try:
        conn = await asyncpg.connect(admin_url)
    except Exception:
        return
    try:
        exists = await conn.fetchval('SELECT 1 FROM pg_database WHERE datname=$1', dbname)
        if not exists:
            await conn.execute(f'CREATE DATABASE "{dbname}"')
    finally:
        await conn.close()

@pytest.fixture(scope='session')
async def db_engine():
    await _ensure_database(MAIN_DB_URL)
    await _ensure_database(TEST_DB_URL)
    main_engine = create_async_engine(MAIN_DB_URL, poolclass=NullPool)
    async with main_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await main_engine.dispose()
    engine = create_async_engine(TEST_DB_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()

@pytest.fixture
async def db_session(db_engine):
    factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as c:
        yield c
    app.dependency_overrides.clear()
'''

files['tests/utils/factories.py'] = r'''# Provides valid request payload factories for StackFlow tests.
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)

_counter = 0

def unique(prefix: str) -> str:
    global _counter
    _counter += 1
    return f'{prefix}-{_counter}'

def user_payload(role='customer'):
    email = f'{unique(role)}@example.com'
    return {'email': email, 'full_name': f'{role.title()} User', 'password': 'password123', 'role': role}

def product_payload():
    n = unique('sku')
    return {'name': f'Product {n}', 'sku': n.upper(), 'description': 'Test product', 'price': '10.00', 'quantity_in_stock': 10, 'low_stock_threshold': 3, 'active': True}

def discount_payload():
    return {'code': unique('SAVE').upper(), 'type': 'percentage', 'value': '10.00', 'expiration_date': (datetime.now(timezone.utc)+timedelta(days=7)).isoformat(), 'usage_limit': 5, 'active': True}

def order_payload(product_id, discount_code=None):
    payload = {'shipping_address': '123 Test Street, Test City', 'items': [{'product_id': str(product_id), 'quantity': 2}]}
    if discount_code:
        payload['discount_code'] = discount_code
    return payload

def return_payload(order_id, line_item_id):
    return {'order_id': str(order_id), 'reason': 'No longer needed', 'items': [{'order_line_item_id': str(line_item_id), 'quantity': 1}]}
'''

files['tests/test_auth.py'] = r'''# Tests authentication registration, login, current user, and invalid token flows.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import user_payload

async def test_register(client):
    response = await client.post('/api/v1/auth/register', json=user_payload())
    assert response.status_code == 201
    assert response.json()['email'].endswith('@example.com')

async def test_login_valid(client):
    payload = user_payload()
    await client.post('/api/v1/auth/register', json=payload)
    response = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    assert response.status_code == 200
    assert response.json()['access_token']

async def test_me(client):
    payload = user_payload()
    await client.post('/api/v1/auth/register', json=payload)
    login = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    token = login.json()['access_token']
    response = await client.get('/api/v1/auth/me', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200
    assert response.json()['email'] == payload['email']

async def test_invalid_token(client):
    response = await client.get('/api/v1/auth/me', headers={'Authorization': 'Bearer invalid'})
    assert response.status_code == 401

async def test_login_invalid(client):
    response = await client.post('/api/v1/auth/login', json={'email': 'missing@example.com', 'password': 'badpass123'})
    assert response.status_code == 401
'''

files['tests/test_products.py'] = r'''# Tests product CRUD, catalog visibility, and low-stock endpoints.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import product_payload, user_payload

async def token(client, role):
    payload = user_payload(role)
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def create_product(client):
    admin = await token(client, 'admin')
    res = await client.post('/api/v1/products', json=product_payload(), headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 201
    return res.json(), admin

async def test_create_product(client):
    data, _ = await create_product(client)
    assert data['sku']

async def test_list_products(client):
    await create_product(client)
    res = await client.get('/api/v1/products')
    assert res.status_code == 200
    assert isinstance(res.json(), list)

async def test_get_product(client):
    data, _ = await create_product(client)
    res = await client.get(f"/api/v1/products/{data['id']}")
    assert res.status_code == 200

async def test_update_product(client):
    data, admin = await create_product(client)
    res = await client.patch(f"/api/v1/products/{data['id']}", json={'quantity_in_stock': 2, 'low_stock_threshold': 5}, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['quantity_in_stock'] == 2

async def test_delete_product(client):
    data, admin = await create_product(client)
    res = await client.delete(f"/api/v1/products/{data['id']}", headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['active'] is False

async def test_low_stock(client):
    data, admin = await create_product(client)
    await client.patch(f"/api/v1/products/{data['id']}", json={'quantity_in_stock': 1, 'low_stock_threshold': 5}, headers={'Authorization': f'Bearer {admin}'})
    res = await client.get('/api/v1/products/low-stock', headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
'''

files['tests/test_discount_codes.py'] = r'''# Tests discount-code create, list, get, update, and deactivate endpoints.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import discount_payload, user_payload

async def admin_token(client):
    payload = user_payload('admin')
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def create_discount(client):
    token = await admin_token(client)
    res = await client.post('/api/v1/discount-codes', json=discount_payload(), headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 201
    return res.json(), token

async def test_create_discount_code(client):
    data, _ = await create_discount(client)
    assert data['code']

async def test_list_discount_codes(client):
    _, token = await create_discount(client)
    res = await client.get('/api/v1/discount-codes', headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200

async def test_get_discount_code(client):
    data, token = await create_discount(client)
    res = await client.get(f"/api/v1/discount-codes/{data['id']}", headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200

async def test_update_discount_code(client):
    data, token = await create_discount(client)
    res = await client.patch(f"/api/v1/discount-codes/{data['id']}", json={'usage_limit': 10}, headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    assert res.json()['usage_limit'] == 10

async def test_delete_discount_code(client):
    data, token = await create_discount(client)
    res = await client.delete(f"/api/v1/discount-codes/{data['id']}", headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    assert res.json()['active'] is False
'''

files['tests/test_orders.py'] = r'''# Tests order placement, list, retrieve, payment, status transitions, cancellation, and stock protection.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import order_payload, product_payload, user_payload

async def make_token(client, role):
    payload = user_payload(role)
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def make_product(client, qty=10):
    admin = await make_token(client, 'admin')
    payload = product_payload(); payload['quantity_in_stock'] = qty
    res = await client.post('/api/v1/products', json=payload, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 201
    return res.json(), admin

async def make_order(client):
    product, admin = await make_product(client)
    customer = await make_token(client, 'customer')
    res = await client.post('/api/v1/orders', json=order_payload(product['id']), headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 201
    return res.json(), customer, admin, product

async def test_create_order(client):
    order, _, _, _ = await make_order(client)
    assert order['status'] == 'pending'
    assert len(order['line_items']) == 1

async def test_list_orders(client):
    _, customer, _, _ = await make_order(client)
    res = await client.get('/api/v1/orders', headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_get_order(client):
    order, customer, _, _ = await make_order(client)
    res = await client.get(f"/api/v1/orders/{order['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_update_order_status(client):
    order, customer, admin, _ = await make_order(client)
    paid = await client.post(f"/api/v1/orders/{order['id']}/pay", headers={'Authorization': f'Bearer {customer}'})
    assert paid.status_code == 200
    res = await client.patch(f"/api/v1/orders/{order['id']}/status", json={'status': 'fulfilled'}, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['status'] == 'fulfilled'

async def test_delete_order(client):
    order, customer, _, _ = await make_order(client)
    res = await client.delete(f"/api/v1/orders/{order['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200
    assert res.json()['status'] == 'cancelled'

async def test_oversell_rejected(client):
    product, _ = await make_product(client, qty=1)
    customer = await make_token(client, 'customer')
    bad = order_payload(product['id']); bad['items'][0]['quantity'] = 2
    res = await client.post('/api/v1/orders', json=bad, headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 409
'''

files['tests/test_returns.py'] = r'''# Tests return request CRUD and staff processing with restocking.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import order_payload, product_payload, return_payload, user_payload

async def make_token(client, role):
    payload = user_payload(role)
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def delivered_order(client):
    admin = await make_token(client, 'admin')
    customer = await make_token(client, 'customer')
    product_payload_data = product_payload()
    product = (await client.post('/api/v1/products', json=product_payload_data, headers={'Authorization': f'Bearer {admin}'})).json()
    order = (await client.post('/api/v1/orders', json=order_payload(product['id']), headers={'Authorization': f'Bearer {customer}'})).json()
    await client.post(f"/api/v1/orders/{order['id']}/pay", headers={'Authorization': f'Bearer {customer}'})
    for status in ['fulfilled', 'shipped', 'delivered']:
        res = await client.patch(f"/api/v1/orders/{order['id']}/status", json={'status': status}, headers={'Authorization': f'Bearer {admin}'})
        assert res.status_code == 200
    order = (await client.get(f"/api/v1/orders/{order['id']}", headers={'Authorization': f'Bearer {customer}'})).json()
    return order, customer, admin

async def create_return(client):
    order, customer, admin = await delivered_order(client)
    res = await client.post('/api/v1/returns', json=return_payload(order['id'], order['line_items'][0]['id']), headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 201
    return res.json(), customer, admin

async def test_create_return(client):
    data, _, _ = await create_return(client)
    assert data['status'] == 'requested'

async def test_list_returns(client):
    _, customer, _ = await create_return(client)
    res = await client.get('/api/v1/returns', headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_get_return(client):
    data, customer, _ = await create_return(client)
    res = await client.get(f"/api/v1/returns/{data['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_update_return(client):
    data, _, admin = await create_return(client)
    res = await client.patch(f"/api/v1/returns/{data['id']}", json={'status': 'approved'}, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['restocked'] is True

async def test_delete_return(client):
    data, customer, _ = await create_return(client)
    res = await client.delete(f"/api/v1/returns/{data['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200
    assert res.json()['status'] == 'rejected'
'''

files['tests/test_reports.py'] = r'''# Tests admin sales reporting endpoint.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import user_payload

async def test_sales_report(client):
    payload = user_payload('admin')
    await client.post('/api/v1/auth/register', json=payload)
    login = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    token = login.json()['access_token']
    res = await client.get('/api/v1/reports/sales', headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    assert 'total_revenue' in res.json()
'''

files['README.md'] = r'''# StackFlow-Backend (StockFlow)

FastAPI backend for a small-retailer inventory and order-management system. It supports JWT authentication, role-aware authorization, products, discount codes, stock-safe ordering, order lifecycle transitions, returns/restocking, low-stock visibility, and admin sales reports.

## Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python3 seed.py
chmod +x ./start.sh && PORT=57137 bash ./start.sh
```

The service runs on port `57137`.

## Environment

Use `.env_1647722f-3c54-46eb-956c-fc9f2595719b` (not `.env`). Key variables:

- `DATABASE_URL=postgresql+asyncpg://myuser:mypassword@localhost:5432/gen_6bb7fd38ae`
- `SECRET_KEY`
- `JWT_ALGORITHM=HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES=30`
- `PORT=57137`

## Endpoints

- `GET /health`
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`
- `POST/GET/PATCH/DELETE /api/v1/products`, `GET /api/v1/products/low-stock`
- `POST/GET/PATCH/DELETE /api/v1/discount-codes`
- `POST/GET /api/v1/orders`, `GET /api/v1/orders/{id}`, `POST /api/v1/orders/{id}/pay`, `PATCH /api/v1/orders/{id}/status`, `POST/DELETE /api/v1/orders/{id}/cancel`
- `POST/GET/PATCH/DELETE /api/v1/returns`
- `GET /api/v1/reports/sales`

## Business Rules

- Prices use `Decimal`/PostgreSQL `NUMERIC(12,2)` to avoid floating-point drift.
- Order creation locks product rows with `SELECT ... FOR UPDATE` and decrements stock in the same transaction to prevent overselling.
- Deactivated products are hidden from the active catalog but preserved for historical order line items.
- Customers can only see/action their own orders and returns.
- Staff/admins manage fulfillment and returns; admins manage catalog, discounts, and reports.

## Tests

```bash
pytest tests/ -v --tb=short
```

Tests use `httpx.AsyncClient` with ASGI transport and a real PostgreSQL test database named by appending `_test` to the configured database.

## Docker

```bash
docker compose up --build
```

## Tree

```text
app/
  core/
  routers/
  database.py
  models.py
  schemas.py
  main.py
tests/
seed.py
requirements.txt
start.sh
start.bat
Dockerfile
docker-compose.yml
Makefile
```
'''

for path, content in files.items():
    full = ROOT / path
    full.parent.mkdir(parents=True, exist_ok=True)
    full.write_text(content, encoding='utf-8')
print(f'Generated {len(files)} files')
