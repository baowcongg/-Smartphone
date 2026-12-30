from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.admin import router as admin_router
from app.api.v1.auth import router as auth_router
from app.api.v1.chat import router as chat_router
from app.api.v1.health import router as health_router
from app.api.v1.newsletter import router as newsletter_router
from app.api.v1.orders import router as orders_router
from app.api.v1.products import router as products_router
from app.api.v1.vouchers import router as vouchers_router
from app.core.config import database_path
from app.core.logging import configure_logging
from app.db.seed_if_empty import seed_catalog_if_empty
from app.db.session import open_database
from app.spa_static_files import mount_frontend

configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """A brand-new deployment starts with an empty database; fill the catalog once."""
    conn = open_database(database_path())
    try:
        seed_catalog_if_empty(conn)
    finally:
        conn.close()
    yield


app = FastAPI(title="Phone wholesale chatbot", lifespan=lifespan)
app.include_router(products_router)
app.include_router(orders_router)
app.include_router(vouchers_router)
app.include_router(newsletter_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(chat_router)
app.include_router(health_router)
mount_frontend(app)  # must stay last: it is a catch-all for everything that is not an API route
