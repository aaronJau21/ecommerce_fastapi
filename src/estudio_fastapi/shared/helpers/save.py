from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


def save[T](db: Session, model: T, text_error:str | None = None) -> T:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=text_error)

    db.refresh(model)
    return model