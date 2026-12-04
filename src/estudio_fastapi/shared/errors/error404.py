from fastapi import HTTPException
from sqlalchemy.orm import Session


def get_or_404[T](db: Session, model: type[T], id: int) -> T:
    obj = db.get(model, id)
    if obj is None:
        raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
    return obj