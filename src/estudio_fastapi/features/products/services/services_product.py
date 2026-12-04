from sqlalchemy import select
from sqlalchemy.orm import Session

from estudio_fastapi.features.Categories.models.category_model import Category
from estudio_fastapi.shared.errors.error404 import get_or_404
from estudio_fastapi.shared.errors.error409 import fail_if_exists
from estudio_fastapi.shared.helpers.save import save

from ..helpers.slug import create_slug
from ..models.product_model import Product
from ..schemas import ProductIn


# Get Product by ID
def get_product_by_id(id: int, db: Session) -> Product:
    return get_or_404(db, Product, id)


# Get Product
def get_product(db: Session) -> list[Product]:
    return list(db.scalars(select(Product)).all())


# Create Product
def create_product(data: ProductIn, db: Session) -> Product:

    get_or_404(db, Category, data.category_id)

    fail_if_exists(
        db,
        Product,
        Product.name == data.name,
        message=f"Product with name '{data.name}' already exists",
    )

    slug = create_slug(data.name)
    fail_if_exists(
        db,
        Product,
        Product.slug == slug,
        message=f"Product with slug '{slug}' already exists",
    )

    product = Product(**data.model_dump(), slug=slug)
    db.add(product)
    return save(db, product)


# Update Product 
def update_product(id: int, data: ProductIn, db: Session) -> Product:
    product = get_or_404(db, Product, id)

    get_or_404(db, Category, data.category_id)

    fail_if_exists(
        db, Product, Product.name == data.name, Product.id != id,
        message=f"Product with name '{data.name}' already exists",
    )

    slug = create_slug(data.name)
    fail_if_exists(
        db, Product, Product.slug == slug, Product.id != id,
        message=f"Product with slug '{slug}' already exists",
    )
    for key, value in data.model_dump().items():
        setattr(product, key, value)
    product.slug = create_slug(data.name)
    return save(db, product)


# Delete Product
def delete_product(id: int, db:Session) -> None:
    product = get_or_404(db, Product, id)
    db.delete(product)
    db.commit()