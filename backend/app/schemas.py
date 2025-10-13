from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class UserRole(str, Enum):
    user = "user"
    admin = "admin"


class PaymentMethod(str, Enum):
    card = "card"
    upi = "upi"
    net_banking = "net_banking"


class PaymentStatus(str, Enum):
    initiated = "initiated"
    success = "success"
    failed = "failed"


class OrderStatus(str, Enum):
    pending = "pending"
    paid = "paid"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"
    refunded = "refunded"


class Brand(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class Category(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class ProductImage(BaseModel):
    id: int
    url: str

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    price: float
    currency: str = "INR"
    brand_id: Optional[int] = None
    category_id: Optional[int] = None
    type: Optional[str] = None
    stock_qty: int = 0
    sku: Optional[str] = None
    image_urls: List[str] = []


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    brand_id: Optional[int] = None
    category_id: Optional[int] = None
    type: Optional[str] = None
    stock_qty: Optional[int] = None


class Product(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    price: float
    currency: str
    brand: Optional[Brand]
    category: Optional[Category]
    type: Optional[str]
    stock_qty: int
    sku: Optional[str]
    images: List[ProductImage] = []

    class Config:
        from_attributes = True


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    title: Optional[str] = None
    comment: Optional[str] = None


class Review(BaseModel):
    id: int
    user_id: int
    product_id: int
    rating: int
    title: Optional[str]
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class WishlistItem(BaseModel):
    id: int
    product: Product

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None


class User(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    role: UserRole = UserRole.user

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CartItemUpsert(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class CartItem(BaseModel):
    id: int
    product: Product
    quantity: int

    class Config:
        from_attributes = True


class OrderItem(BaseModel):
    id: int
    product_id: int
    product_name: str
    unit_price: float
    quantity: int

    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    payment_method: PaymentMethod
    shipping_name: Optional[str] = None
    shipping_address_line1: Optional[str] = None
    shipping_address_line2: Optional[str] = None
    shipping_city: Optional[str] = None
    shipping_state: Optional[str] = None
    shipping_postal_code: Optional[str] = None
    shipping_country: Optional[str] = None


class Order(BaseModel):
    id: int
    status: OrderStatus
    total_amount: float
    currency: str
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    items: List[OrderItem]
    invoice_path: Optional[str] = None

    class Config:
        from_attributes = True


class SupportTicketCreate(BaseModel):
    subject: str
    message: str


class SupportTicket(BaseModel):
    id: int
    subject: str
    status: str

    class Config:
        from_attributes = True
