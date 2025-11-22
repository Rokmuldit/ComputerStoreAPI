from typing import Optional, Union, Literal, Annotated
from pydantic import BaseModel, Field, ConfigDict, field_validator
from decimal import Decimal
from uuid import UUID
from app.product.enums import CategoryModel, Category

# --- Базова схема (Create/Read) ---
class ProductBase(BaseModel):
    name: str
    price: Decimal
    description: Optional[str] = None
    quantity: int = 0

# --- Базова схема для PATCH ---
class ProductUpdateBase(BaseModel):
    name: Optional[str] = None
    price: Optional[Decimal] = None
    description: Optional[str] = None
    quantity: Optional[int] = None
    category: Optional[Union[CategoryModel, str]] = None

class ProductOut(ProductBase):
    id: UUID
    category: Optional[Union[CategoryModel, str]]
    product_type: str
    model_config = ConfigDict(from_attributes=True)

    @field_validator('category', mode='before')
    def convert_category_enum_to_string(cls, v):
        if isinstance(v, (CategoryModel, int)):
            return Category.to_string(v)
        return v

class ProductFilterParams(BaseModel):
    name: Optional[str] = Field(None, description="Пошук за назвою (часткове співпадіння)")
    description: Optional[str] = Field(None, description="Пошук за описом")
    min_price: Optional[Decimal] = Field(None, ge=0, description="Мінімальна ціна")
    max_price: Optional[Decimal] = Field(None, ge=0, description="Максимальна ціна")
    category: Optional[CategoryModel] = Field(None, description="Фільтр за категорією")
    product_type: Optional[str] = Field(None, description="Фільтр за типом (video_card, processor...)")

    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)

# --- 1. VideoCard ---
class VideoCardCreate(ProductBase):
    vram: int
    clock_speed: float
    architecture: str

class VideoCardUpdate(ProductUpdateBase):
    vram: Optional[int] = None
    clock_speed: Optional[float] = None
    architecture: Optional[str] = None

class VideoCardOut(VideoCardCreate):
    id: UUID
    category: Optional[Union[CategoryModel, str]]
    product_type: str
    model_config = ConfigDict(from_attributes=True)

    @field_validator('category', mode='before')
    def convert_category_enum_to_string(cls, v):
        if isinstance(v, (CategoryModel, int)):
            return Category.to_string(v)
        return v

class VideoCardFilterParams(ProductFilterParams):
    min_vram: Optional[int] = Field(None, description="Мін. об'єм відеопам'яті")
    architecture: Optional[str] = Field(None, description="Архітектура (напр. Ada Lovelace)")

# --- 2. Processor ---
class ProcessorCreate(ProductBase):
    clock_speed: float
    cores: int
    threads: int
    socket: str

class ProcessorUpdate(ProductUpdateBase):
    clock_speed: Optional[float] = None
    cores: Optional[int] = None
    threads: Optional[int] = None
    socket: Optional[str] = None

class ProcessorOut(ProcessorCreate):
    id: UUID
    category: Optional[Union[CategoryModel, str]]
    product_type: str
    model_config = ConfigDict(from_attributes=True)

    @field_validator('category', mode='before')
    def convert_category_enum_to_string(cls, v):
        if isinstance(v, (CategoryModel, int)):
            return Category.to_string(v)
        return v

class ProcessorFilterParams(ProductFilterParams):
    min_cores: Optional[int] = Field(None, description="Мін. кількість ядер")
    socket: Optional[str] = Field(None, description="Сокет")

# --- 3. Motherboard ---
class MotherboardCreate(ProductBase):
    socket: str
    max_ram_slots: int
    form_factor: str

class MotherboardUpdate(ProductUpdateBase):
    socket: Optional[str] = None
    max_ram_slots: Optional[int] = None
    form_factor: Optional[str] = None

class MotherboardOut(MotherboardCreate):
    id: UUID
    category: Optional[Union[CategoryModel, str]]
    product_type: str
    model_config = ConfigDict(from_attributes=True)

    @field_validator('category', mode='before')
    def convert_category_enum_to_string(cls, v):
        if isinstance(v, (CategoryModel, int)):
            return Category.to_string(v)
        return v

class MotherboardFilterParams(ProductFilterParams):
    socket: Optional[str] = None
    form_factor: Optional[str] = None

# --- 4. RAM ---
class RAMCreate(ProductBase):
    clock_speed: float
    capacity: int
    memory_type: str

class RAMUpdate(ProductUpdateBase):
    clock_speed: Optional[float] = None
    capacity: Optional[int] = None
    memory_type: Optional[str] = None

class RAMOut(RAMCreate):
    id: UUID
    category: Optional[Union[CategoryModel, str]]
    product_type: str
    model_config = ConfigDict(from_attributes=True)

    @field_validator('category', mode='before')
    def convert_category_enum_to_string(cls, v):
        if isinstance(v, (CategoryModel, int)):
            return Category.to_string(v)
        return v

class RAMFilterParams(ProductFilterParams):
    memory_type: Optional[str] = Field(None, description="Тип пам'яті (DDR4, DDR5)")
    min_capacity: Optional[int] = None

# --- 5. PowerSupply ---
class PowerSupplyCreate(ProductBase):
    power_watts: int
    certification: str

class PowerSupplyUpdate(ProductUpdateBase):
    power_watts: Optional[int] = None
    certification: Optional[str] = None

class PowerSupplyOut(PowerSupplyCreate):
    id: UUID
    category: Optional[Union[CategoryModel, str]]
    product_type: str
    model_config = ConfigDict(from_attributes=True)

    @field_validator('category', mode='before')
    def convert_category_enum_to_string(cls, v):
        if isinstance(v, (CategoryModel, int)):
            return Category.to_string(v)
        return v

class PowerSupplyFilterParams(ProductFilterParams):
    min_watts: Optional[int] = None
    certification: Optional[str] = None

# --- 6. Computer ---
class ComputerCreate(ProductBase):
    motherboard: str
    processor: str
    video_card: str
    power_supply: str
    ram: str

class ComputerUpdate(ProductUpdateBase):
    motherboard: Optional[str] = None
    processor: Optional[str] = None
    video_card: Optional[str] = None
    power_supply: Optional[str] = None
    ram: Optional[str] = None

class ComputerOut(ComputerCreate):
    id: UUID
    category: Optional[Union[CategoryModel, str]]
    product_type: str
    model_config = ConfigDict(from_attributes=True)

    @field_validator('category', mode='before')
    def convert_category_enum_to_string(cls, v):
        if isinstance(v, (CategoryModel, int)):
            return Category.to_string(v)
        return v

class ComputerFilterParams(ProductFilterParams):
    processor: Optional[str] = Field(None, description="Пошук за назвою процесора")
    video_card: Optional[str] = Field(None, description="Пошук за назвою відеокарти")