import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Numeric, ForeignKey, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Order(Base):
    __tablename__ = 'orders'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    patronymic = Column(String, nullable=True)
    phone_number = Column(String, nullable=False)

    items = Column(JSONB, nullable=False) # [{"product_id": "uuid", "quantity": 2, "price": 100}, ...]
    total_amount = Column(Numeric(10, 2), nullable=False)
    is_paid = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    manager_id = Column(UUID(as_uuid=True), ForeignKey('store_manager.id', ondelete='SET NULL'), nullable=True)
    manager = relationship("StoreManager", backref="orders")