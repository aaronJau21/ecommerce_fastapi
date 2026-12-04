from fastapi import FastAPI

from estudio_fastapi.config.database import Base, engine
from estudio_fastapi.features.products.router import products_router

Base.metadata.create_all(engine)

app = FastAPI(title="Ecommerce API")
app.include_router(products_router)


@app.get("/")
def home():
    return {"message": "Ecommerce API is running!"}
