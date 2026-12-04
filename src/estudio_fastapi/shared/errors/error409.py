from typing import Any

from fastapi import HTTPException
from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import Session


def fail_if_exists(
    db: Session, model: type[Any], *conditions: ColumnElement[bool], message: str
) -> None:
    exists = db.scalar(select(model.id).where(*conditions).limit(1))
    if exists is not None:
        raise HTTPException(status_code=409, detail=message)
