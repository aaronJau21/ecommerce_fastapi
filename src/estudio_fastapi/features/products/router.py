from fastapi import APIRouter

from estudio_fastapi.config.database import DbSession

from .schemas import ProductIn, ProductOut
from .services import services_product as services

products_router = APIRouter(prefix="/products", tags=["products"])


@products_router.get("", response_model=list[ProductOut])
def list_products(db: DbSession):
    return services.get_product(db)


@products_router.get("/{id}", response_model=ProductOut)
def get_product(id: int, db: DbSession):
    return services.get_product_by_id(id, db)


@products_router.post("", response_model=ProductOut, status_code=201)
def create_product(data: ProductIn, db: DbSession):
    return services.create_product(data, db)


@products_router.put("/{id}", response_model=ProductOut)
def update_product(id: int, data: ProductIn, db: DbSession):
    return services.update_product(id, data, db)


@products_router.delete("/{id}", status_code=204)
def delete_product(id: int, db: DbSession):
    return services.delete_product(id, db)
