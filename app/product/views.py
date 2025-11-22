from typing import List, Type
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.deps import get_db
from app.auth import verify_token

from app.product.service import (
    ProductService, global_product_service,
    VideoCardService, ProcessorService, MotherboardService,
    RAMService, PowerSupplyService, ComputerService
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


# --- Фабрика Роутерів ---
def create_product_router(
        prefix: str,
        tags: List[str],
        service_cls: Type[ProductService],
        create_schema: Type[BaseModel],
        update_schema: Type[BaseModel],
        out_schema: Type[BaseModel],
        filter_schema: Type[BaseModel]
) -> APIRouter:
    router = APIRouter(prefix=prefix, tags=tags)
    service_instance = service_cls()

    @router.get("/", response_model=List[out_schema], dependencies=[Depends(verify_token)])
    async def get_all_items(
            session: AsyncSession = Depends(get_db)
    ):
        return await service_instance.get_all(session)

    @router.get("/search", response_model=List[out_schema], dependencies=[Depends(verify_token)])
    async def search(
            # FastAPI автоматично розкладе поля filter_schema в Query параметри
            filters: filter_schema = Depends(),
            session: AsyncSession = Depends(get_db)
    ):
        return await service_instance.search(session, filters)

    @router.get("/{item_id}", response_model=out_schema, dependencies=[Depends(verify_token)])
    async def get_item(
            item_id: UUID,
            session: AsyncSession = Depends(get_db)
    ):
        item = await service_instance.get(session, item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        return item

    @router.post(
        "/",
        response_model=out_schema,
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(verify_token)]
    )
    async def create_item(
            item_data: create_schema,
            session: AsyncSession = Depends(get_db),
    ):
        return await service_instance.create(session, item_data)

    @router.patch(
        "/{item_id}",
        response_model=out_schema,
        dependencies=[Depends(verify_token)]
    )
    async def update_item(
            item_id: UUID,
            item_data: update_schema,
            session: AsyncSession = Depends(get_db),
    ):
        updated_item = await service_instance.patch(session, item_id, item_data)
        if not updated_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        return updated_item

    @router.delete(
        "/{item_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        dependencies=[Depends(verify_token)]
    )
    async def delete_item(
            item_id: UUID,
            session: AsyncSession = Depends(get_db),
    ):
        deleted = await service_instance.delete(session, item_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        return None

    return router

# --- Створення та реєстрація роутерів ---
router = APIRouter(
    prefix="/products",
)

@router.get("/", response_model=List[ProductOut], dependencies=[Depends(verify_token)], tags=["Products"])
async def get_all_products(session: AsyncSession = Depends(get_db)):
    return await global_product_service.get_all(session)

@router.get("/search", response_model=List[ProductOut], dependencies=[Depends(verify_token)], tags=["Products"])
async def search_products(session: AsyncSession = Depends(get_db), filters: ProductFilterParams = Depends()):
    """
        Пошук товарів за фільтрами:
        - ?name=Intel
        - ?description=Intel Intel
        - ?min_price=100&max_price=500
        - ?category=10
        - ?product_type=video_card
    """
    return await global_product_service.search(session, filters)

@router.get("/{product_id}", dependencies=[Depends(verify_token)], tags=["Products"])
async def get_product(product_id: UUID, session: AsyncSession = Depends(get_db)):
    return await global_product_service.get(session, product_id)


# 1. Відеокарти
video_card_router = create_product_router(
    prefix="/video-cards",
    tags=["Products: Video Cards"],
    service_cls=VideoCardService,
    create_schema=VideoCardCreate,
    update_schema=VideoCardUpdate,
    out_schema=VideoCardOut,
    filter_schema=VideoCardFilterParams
)

# 2. Процесори
processor_router = create_product_router(
    prefix="/processors",
    tags=["Products: Processors"],
    service_cls=ProcessorService,
    create_schema=ProcessorCreate,
    update_schema=ProcessorUpdate,
    out_schema=ProcessorOut,
    filter_schema=ProcessorFilterParams
)

# 3. Материнські плати
motherboard_router = create_product_router(
    prefix="/motherboards",
    tags=["Products: Motherboards"],
    service_cls=MotherboardService,
    create_schema=MotherboardCreate,
    update_schema=MotherboardUpdate,
    out_schema=MotherboardOut,
    filter_schema=MotherboardFilterParams
)

# 4. Оперативна пам'ять
ram_router = create_product_router(
    prefix="/ram",
    tags=["Products: RAM"],
    service_cls=RAMService,
    create_schema=RAMCreate,
    update_schema=RAMUpdate,
    out_schema=RAMOut,
    filter_schema=RAMFilterParams
)

# 5. Блоки живлення
power_supply_router = create_product_router(
    prefix="/power-supplies",
    tags=["Products: Power Supplies"],
    service_cls=PowerSupplyService,
    create_schema=PowerSupplyCreate,
    update_schema=PowerSupplyUpdate,
    out_schema=PowerSupplyOut,
    filter_schema=PowerSupplyFilterParams
)

# 6. Комп'ютери
computer_router = create_product_router(
    prefix="/computers",
    tags=["Products: Computers"],
    service_cls=ComputerService,
    create_schema=ComputerCreate,
    update_schema=ComputerUpdate,
    out_schema=ComputerOut,
    filter_schema=ComputerFilterParams
)

# Підключаємо всі роутери до головного
router.include_router(video_card_router)
router.include_router(processor_router)
router.include_router(motherboard_router)
router.include_router(ram_router)
router.include_router(power_supply_router)
router.include_router(computer_router)