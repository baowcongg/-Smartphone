import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.session import get_conn
from app.schemas.product import BrandModels, ProductListInput, Product, TextSearchInput
from app.repositories.product_repository import (
    get_product_detail,
    list_brand_models,
    search_products,
    search_products_by_text,
)

router = APIRouter(prefix="/api")


@router.get("/products")
def list_products(
    query: Annotated[ProductListInput, Query()],
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> dict[str, list[Product]]:
    """Storefront listing; query params mirror the search_products tool input plus featured_only."""
    return {"products": search_products(conn, query, featured_only=query.featured_only, category=query.category)}


# Registered before /products/{product_id}, otherwise "models" and "search" would be parsed as ids.
@router.get("/products/models")
def phone_models(conn: Annotated[sqlite3.Connection, Depends(get_conn)]) -> dict[str, list[BrandModels]]:
    """All brands with their model names, for the storefront "Điện thoại" menu."""
    return {"brands": list_brand_models(conn)}



@router.get("/products/search")
def search_products_text(
    query: Annotated[TextSearchInput, Query()],
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> dict[str, list[Product]]:
    """Free-text search used by the header search box."""
    return {"products": search_products_by_text(conn, query.q, query.limit, query.category)}


@router.get("/products/{product_id}")
def product_detail(
    product_id: int,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> Product:
    """Single product, used by the product detail page."""
    product = get_product_detail(conn, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
