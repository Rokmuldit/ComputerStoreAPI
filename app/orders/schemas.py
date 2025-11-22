from typing import List, Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from zoneinfo import ZoneInfo


class OrderItemSchema(BaseModel):
    product_id: UUID
    quantity: int = Field(..., gt=0)  # Кількість більше 0

class OrderItemSchemaOut(BaseModel):
    product_id: UUID
    quantity: int
    price: float
    name: str
    product_type: str

class OrderCreate(BaseModel):
    first_name: str
    last_name: str
    patronymic: Optional[str] = None
    phone_number: str
    items: List[OrderItemSchema]

class OrderOut(BaseModel):
    first_name: str
    last_name: str
    patronymic: Optional[str] = None
    phone_number: str
    items: List[OrderItemSchemaOut]
    id: UUID
    total_amount: Decimal
    created_at: str
    is_paid: bool

    class Config:
        from_attributes = True

    @field_validator("created_at", mode="before")
    def format_datetime(cls, value: datetime) -> str:
        """
        Конвертує UTC час з бази в Київський час та форматує у рядок.
        """
        if value is None:
            return ""
        if value.tzinfo is None:
            value = value.replace(tzinfo=ZoneInfo("UTC"))
        kiev_time = value.astimezone(ZoneInfo("Europe/Kiev"))
        return kiev_time.strftime("%Y.%m.%d %H:%M")

class OrderUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    patronymic: Optional[str] = None
    phone_number: Optional[str] = None
    items: Optional[List[OrderItemSchema]] = None
    total_amount: Optional[Decimal] = None
    is_paid: Optional[bool] = None

class OrderConfirm(BaseModel):
    manager_id: UUID

class OrderInfoByMonth(BaseModel):
    month: int
    year: int
    total_amount: Decimal
    total_orders: int