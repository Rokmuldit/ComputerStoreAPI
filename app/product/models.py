import uuid
import enum
from sqlalchemy import Column, Integer, String, Numeric, Text, ForeignKey, Float, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
from app.product.enums import CategoryModel


class Product(Base):
    __tablename__ = 'products'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    description = Column(Text)
    quantity = Column(Integer, default=0)
    category = Column(Enum(CategoryModel), nullable=False)
    product_type = Column(String(50))

    __mapper_args__ = {
        'polymorphic_identity': 'product',
        'polymorphic_on': product_type
    }


# --- Комплектуючи ---

class VideoCard(Product):
    __tablename__ = 'video_cards'

    id = Column(UUID(as_uuid=True), ForeignKey('products.id', ondelete='CASCADE'), primary_key=True)

    vram = Column(Integer)
    clock_speed = Column(Float)
    architecture = Column(String)

    __mapper_args__ = {
        'polymorphic_identity': 'video_card',
    }


class Processor(Product):
    __tablename__ = 'processors'

    id = Column(UUID(as_uuid=True), ForeignKey('products.id', ondelete='CASCADE'), primary_key=True)

    clock_speed = Column(Float)
    cores = Column(Integer)
    threads = Column(Integer)
    socket = Column(String)

    __mapper_args__ = {
        'polymorphic_identity': 'processor',
    }


class Motherboard(Product):
    __tablename__ = 'motherboards'

    id = Column(UUID(as_uuid=True), ForeignKey('products.id', ondelete='CASCADE'), primary_key=True)

    socket = Column(String)
    max_ram_slots = Column(Integer)
    form_factor = Column(String)

    __mapper_args__ = {
        'polymorphic_identity': 'motherboard',
    }


class RAM(Product):
    __tablename__ = 'ram_modules'

    id = Column(UUID(as_uuid=True), ForeignKey('products.id', ondelete='CASCADE'), primary_key=True)

    clock_speed = Column(Float)
    capacity = Column(Integer)
    memory_type = Column(String)

    __mapper_args__ = {
        'polymorphic_identity': 'ram',
    }


class PowerSupply(Product):
    __tablename__ = 'power_supplies'

    id = Column(UUID(as_uuid=True), ForeignKey('products.id', ondelete='CASCADE'), primary_key=True)

    power_watts = Column(Integer)
    certification = Column(String)

    __mapper_args__ = {
        'polymorphic_identity': 'power_supply',
    }


# --- Комп'ютер ---

class Computer(Product):
    __tablename__ = 'computers'

    id = Column(UUID(as_uuid=True), ForeignKey('products.id', ondelete='CASCADE'), primary_key=True)

    motherboard = Column(String)
    processor = Column(String)
    video_card = Column(String)
    power_supply = Column(String)
    ram = Column(String)

    __mapper_args__ = {
        'polymorphic_identity': 'computer',
    }