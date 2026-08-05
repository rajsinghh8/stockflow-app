# Defines Pydantic v2 schemas for StackFlow API requests and responses.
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

class UserCreate(UserBase):
    password: str = Field(min_length=8)

class UserRead(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    role: Role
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
