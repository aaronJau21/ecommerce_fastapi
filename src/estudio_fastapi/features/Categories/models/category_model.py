from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from estudio_fastapi.config.database import Base

if TYPE_CHECKING:
    from estudio_fastapi.features.products.models.product_model import Product

class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    products: Mapped[list["Product"]] = relationship(
        back_populates="category", passive_deletes="all"
    )
