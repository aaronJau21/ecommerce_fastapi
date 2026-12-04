from fastapi import APIRouter

category_router = APIRouter(prefix="/categories", tags=["categories"])


# @category_router.get("", response_model=list[])