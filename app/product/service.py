from typing import TypeVar, Generic, Type, List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.product.enums import CategoryModel

from app.product.models import (
    Product, VideoCard, Processor, Motherboard, RAM, PowerSupply, Computer
)
from app.product.schemas import (
    ProductBase, ProductUpdateBase, ProductOut, ProductFilterParams,
    VideoCardCreate, VideoCardUpdate, VideoCardOut, VideoCardFilterParams,
    ProcessorCreate, ProcessorUpdate, ProcessorOut, ProcessorFilterParams,
    MotherboardCreate, MotherboardUpdate, MotherboardOut, MotherboardFilterParams,
    RAMCreate, RAMUpdate, RAMOut, RAMFilterParams,
    PowerSupplyCreate, PowerSupplyUpdate, PowerSupplyOut, PowerSupplyFilterParams,
    ComputerCreate, ComputerUpdate, ComputerOut, ComputerFilterParams
)

# --- Generics (Змінні типів) ---
ModelType = TypeVar("ModelType", bound=Product)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)
OutSchemaType = TypeVar("OutSchemaType", bound=BaseModel)
FilterSchemaType = TypeVar("FilterSchemaType", bound=ProductFilterParams)


class ProductService(Generic[ModelType, CreateSchemaType, UpdateSchemaType, OutSchemaType, FilterSchemaType]):
    """
    Базовий сервіс, що реалізує CRUD операції для будь-якого типу товару.
    """
    def __init__(self, model: Type[ModelType]):
        self.model = model
        self.default_category: Optional[CategoryModel] = None
        self.product_type = "product"

    async def get(self, session: AsyncSession, product_id: UUID) -> Optional[OutSchemaType]:
        query = select(self.model).where(self.model.id == product_id)
        result = await session.execute(query)
        obj = result.scalar_one_or_none()
        if not obj:
            return None
        return self.out_schema.model_validate(obj)

    async def get_all(self, session: AsyncSession) -> List[OutSchemaType]:
        query = select(self.model)
        result = await session.execute(query)
        objects = result.scalars().all()
        return [self.out_schema.model_validate(obj) for obj in objects]

    async def create(self, session: AsyncSession, data: CreateSchemaType) -> OutSchemaType:
        obj_data = data.model_dump()
        obj_data['category'] = self.default_category
        obj_data['product_type'] = self.product_type
        db_obj = self.model(**obj_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return self.out_schema.model_validate(db_obj)

    async def patch(
            self,
            session: AsyncSession,
            product_id: UUID,
            data: UpdateSchemaType
    ) -> Optional[OutSchemaType]:
        """
        Часткове оновлення.
        """
        query = select(self.model).where(self.model.id == product_id)
        result = await session.execute(query)
        db_obj = result.scalar_one_or_none()

        if not db_obj:
            return None

        update_data = data.model_dump(exclude_unset=True) # exclude_unset=True - беремо тільки те, що передали

        for key, value in update_data.items():
            setattr(db_obj, key, value)

        await session.commit()
        await session.refresh(db_obj)

        return self.out_schema.model_validate(db_obj)

    async def delete(self, session: AsyncSession, product_id: UUID) -> bool:
        query = select(Product).where(Product.id == product_id)
        result = await session.execute(query)
        db_obj = result.scalar_one_or_none()
        if not db_obj:
            return False
        await session.delete(db_obj)
        await session.commit()
        return True

    def _apply_specific_filters(self, query, filters: FilterSchemaType):
        return query

    async def search(
            self,
            session: AsyncSession,
            filters: FilterSchemaType
    ) -> List[OutSchemaType]:
        query = select(self.model)

        if filters.name:
            query = query.where(self.model.name.ilike(f"%{filters.name}%"))
        if filters.min_price is not None:
            query = query.where(self.model.price >= filters.min_price)
        if filters.max_price is not None:
            query = query.where(self.model.price <= filters.max_price)

        query = self._apply_specific_filters(query, filters)
        query = query.offset(filters.offset).limit(filters.limit)

        result = await session.execute(query)
        objects = result.scalars().all()

        return [self.out_schema.model_validate(obj) for obj in objects]

class GlobalProductService(ProductService[Product, ProductBase, ProductUpdateBase, ProductOut, ProductFilterParams]):
    def __init__(self):
        super().__init__(model=Product)
        self.out_schema = ProductOut
        self.out_schemas_map = {
            "video_card": VideoCardOut,
            "processor": ProcessorOut,
            "motherboard": MotherboardOut,
            "ram": RAMOut,
            "power_supply": PowerSupplyOut,
            "computer": ComputerOut
        }
        self.models_map = {
            "video_card": VideoCard,
            "processor": Processor,
            "motherboard": Motherboard,
            "ram": RAM,
            "power_supply": PowerSupply,
            "computer": Computer
        }
        self.default_category = CategoryModel.COMPONENTS

    async def _convert_to_schema(self, session: AsyncSession, obj: Product, product_id: UUID) -> BaseModel:
        product_type = getattr(obj, 'product_type', None)
        if product_type in self.out_schemas_map:
            model = self.models_map[product_type]
            query = select(model).where(self.model.id == product_id)
            result = await session.execute(query)
            obj = result.scalar_one_or_none()
            return self.out_schemas_map[product_type].model_validate(obj)
        return self.out_schema.model_validate(obj)

    async def get(self, session: AsyncSession, product_id: UUID) -> Optional[OutSchemaType]:
        query = select(self.model).where(self.model.id == product_id)
        result = await session.execute(query)
        obj = result.scalar_one_or_none()
        if not obj:
            return None
        return await self._convert_to_schema(session, obj, product_id)

    async def search(
            self,
            session: AsyncSession,
            filters: ProductFilterParams
    ) -> List[OutSchemaType]:
        query = select(self.model)

        if filters.name:
            query = query.where(self.model.name.ilike(f"%{filters.name}%"))
        if filters.description:
            query = query.where(self.model.description.ilike(f"%{filters.description}%"))
        if filters.min_price is not None:
            query = query.where(self.model.price >= filters.min_price)
        if filters.max_price is not None:
            query = query.where(self.model.price <= filters.max_price)
        if filters.category:
            query = query.where(self.model.category == filters.category)
        if filters.product_type:
            query = query.where(self.model.product_type == filters.product_type)

        query = query.offset(filters.offset).limit(filters.limit)

        result = await session.execute(query)
        products = result.scalars().all()

        return [self.out_schema.model_validate(obj) for obj in products]


global_product_service = GlobalProductService()


class VideoCardService(
    ProductService[VideoCard, VideoCardCreate, VideoCardUpdate, VideoCardOut, VideoCardFilterParams]):
    def __init__(self):
        super().__init__(model=VideoCard)
        self.out_schema = VideoCardOut
        self.default_category = CategoryModel.COMPONENTS
        self.product_type = "video_card"

    def _apply_specific_filters(self, query, filters: VideoCardFilterParams):
        if filters.min_vram is not None:
            query = query.where(self.model.vram >= filters.min_vram)
        if filters.architecture:
            query = query.where(self.model.architecture.ilike(f"%{filters.architecture}%"))
        return query


class ProcessorService(
    ProductService[Processor, ProcessorCreate, ProcessorUpdate, ProcessorOut, ProcessorFilterParams]):
    def __init__(self):
        super().__init__(model=Processor)
        self.out_schema = ProcessorOut
        self.default_category = CategoryModel.COMPONENTS
        self.product_type = "processor"

    def _apply_specific_filters(self, query, filters: ProcessorFilterParams):
        if filters.min_cores is not None:
            query = query.where(self.model.cores >= filters.min_cores)
        if filters.socket:
            query = query.where(self.model.socket.ilike(f"%{filters.socket}%"))
        return query


class MotherboardService(
    ProductService[Motherboard, MotherboardCreate, MotherboardUpdate, MotherboardOut, MotherboardFilterParams]):
    def __init__(self):
        super().__init__(model=Motherboard)
        self.out_schema = MotherboardOut
        self.default_category = CategoryModel.COMPONENTS
        self.product_type = "motherboard"

    def _apply_specific_filters(self, query, filters: MotherboardFilterParams):
        if filters.socket:
            query = query.where(self.model.socket.ilike(f"%{filters.socket}%"))
        if filters.form_factor:
            query = query.where(self.model.form_factor.ilike(f"%{filters.form_factor}%"))
        return query


class RAMService(ProductService[RAM, RAMCreate, RAMUpdate, RAMOut, RAMFilterParams]):
    def __init__(self):
        super().__init__(model=RAM)
        self.out_schema = RAMOut
        self.default_category = CategoryModel.COMPONENTS
        self.product_type = "ram"

    def _apply_specific_filters(self, query, filters: RAMFilterParams):
        if filters.memory_type:
            query = query.where(self.model.memory_type.ilike(f"%{filters.memory_type}%"))
        if filters.min_capacity:
            query = query.where(self.model.capacity >= filters.min_capacity)
        return query


class PowerSupplyService(
    ProductService[PowerSupply, PowerSupplyCreate, PowerSupplyUpdate, PowerSupplyOut, PowerSupplyFilterParams]):
    def __init__(self):
        super().__init__(model=PowerSupply)
        self.out_schema = PowerSupplyOut
        self.default_category = CategoryModel.COMPONENTS
        self.product_type = "power_supply"

    def _apply_specific_filters(self, query, filters: PowerSupplyFilterParams):
        if filters.min_watts:
            query = query.where(self.model.power_watts >= filters.min_watts)
        if filters.certification:
            query = query.where(self.model.certification.ilike(f"%{filters.certification}%"))
        return query


class ComputerService(ProductService[Computer, ComputerCreate, ComputerUpdate, ComputerOut, ComputerFilterParams]):
    def __init__(self):
        super().__init__(model=Computer)
        self.out_schema = ComputerOut
        self.default_category = CategoryModel.COMPUTERS
        self.product_type = "computer"

    def _apply_specific_filters(self, query, filters: ComputerFilterParams):
        if filters.processor:
            query = query.where(self.model.processor.ilike(f"%{filters.processor}%"))
        if filters.video_card:
            query = query.where(self.model.video_card.ilike(f"%{filters.video_card}%"))
        return query
