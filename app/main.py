from fastapi import FastAPI
from app.store_manager.views import router as store_manager_router
from app.product.views import router as product_router
from app.orders.views import router as orders_order

app = FastAPI()

app.include_router(store_manager_router)
app.include_router(product_router)
app.include_router(orders_order)