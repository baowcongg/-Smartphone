from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.chat import router as chat_router
from app.api.v1.health import router as health_router
from app.api.v1.orders import router as orders_router
from app.api.v1.products import router as products_router
from app.api.v1.vouchers import router as vouchers_router
from app.core.logging import configure_logging

configure_logging()

app = FastAPI(title="Phone wholesale chatbot")
app.include_router(products_router)
app.include_router(orders_router)
app.include_router(vouchers_router)
app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(health_router)
