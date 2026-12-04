from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    price: Decimal = Field(gt=0, decimal_places=2)
    stock: int = Field(ge=0)
    category_id: int


class ProductOut(ProductIn):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int
    slug: str
    image: str | None
    active: bool
