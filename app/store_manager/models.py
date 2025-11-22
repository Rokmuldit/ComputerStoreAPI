from app.database import Base
from app.store_manager.enums import RoleModel

from sqlalchemy import Column, Integer, String, ForeignKey, Enum, Date
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import relationship

import uuid

class StoreManager(Base):
    __tablename__ = "store_manager"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        nullable=False
    )
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    patronymic = Column(String, nullable=False)
    date_of_birth = Column(Date, nullable=False)
    role = Column(Enum(RoleModel), nullable=False)
    phone_number = Column(String, nullable=False)
