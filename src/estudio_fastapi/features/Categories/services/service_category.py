from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from estudio_fastapi.shared.errors.error404 import get_or_404
from estudio_fastapi.shared.errors.error409 import fail_if_exists
from estudio_fastapi.shared.helpers.save import save

from ..models.category_model import Category
from ..schemas import CategoryIn


def list_categories(db: Session) -> list[Category]:
    return list(db.scalars(select(Category)).all())


def get_category_by_id(id: int, db: Session) -> Category:
    return get_or_404(db, Category, id)


def create_category(data: CategoryIn, db: Session) -> Category:
    fail_if_exists(
        db,
        Category,
        Category.name == data.name,
        message=f"Category with name '{data.name}' already exists",
    )

    category = Category(**data.model_dump())
    db.add(category)
    return save(db, category)


def update_category(id: int, data: CategoryIn, db: Session) -> Category:
    category = get_or_404(db, Category, id)

    fail_if_exists(
        db,
        Category,
        Category.name == data.name,
        Category.id != id,
        message=f"Category with name '{data.name}' already exists",
    )

    for key, value in data.model_dump().items():
        setattr(category, key, value)

    return save(db, category)


def delete_category(id: int, db: Session) -> None:
    category = get_or_404(db, Category, id)
    db.delete(category)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Category has products and cannot be deleted"
        )
